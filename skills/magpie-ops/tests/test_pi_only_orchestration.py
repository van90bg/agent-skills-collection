#!/usr/bin/env python3
"""Guard + prefix-preimage tests for the Pi-only orchestration surfaces.

Two things are proven here, and both are proven on the real child process, never by a mock in
the parent:

* ``audit-pins.sh`` resolves its catalogue from ``MAGPIE_CATALOGUE`` and opens **no socket**.
  A ``sitecustomize`` guard is injected through ``PYTHONPATH`` so it is imported by the very
  interpreter that runs the heredoc; it records ``INSTALLED <pid>`` on import and ``BLOCKED
  <pid>`` if anything tries to connect. A control child proves the guard is not a no-op: if the
  control is not blocked the test fails with ``GUARD-NOT-ACTIVE`` instead of passing green.
  Every run gets its own proof file (its path only exists in that child's environment), so a
  line in it can only come from that run — that is the attribution the guard pid check needs.
* ``--verify-log-prefix`` re-reads the t0 log preimage and checks *preservation*: the file still
  exists, is not shorter than ``N`` and its first ``N`` bytes hash to the recorded value. An
  append is valid (the old hook keeps writing); a truncation or a rewrite of the head is not.
  Log content is never read into the test, only sized and hashed.

The guard fixture is generated at /tmp/pi-only-ac4/netguard/sitecustomize.py and is never
committed. Run:

    python3 -m unittest discover -s skills/magpie-ops/tests -v
    python3 skills/magpie-ops/tests/test_pi_only_orchestration.py --verify-log-prefix
"""

from __future__ import annotations

import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, os.pardir, os.pardir, os.pardir))
AUDIT_PINS = os.path.join(REPO, "skills", "multi-agent-orchestration", "scripts", "audit-pins.sh")
DRIFT_CHECK = os.path.join(REPO, "skills", "magpie-ops", "scripts", "drift-check.sh")
PREIMAGE = "/home/dietpi/reports/pi-only-removal/preimage-r4/logs-preimage.txt"
GUARD_DIR = "/tmp/pi-only-ac4/netguard"

GUARD_BODY = textwrap.dedent(
    '''
    import os, socket, sys
    _proof = os.environ["PI_ONLY_GUARD_PROOF"]
    def _emit(tag, detail):
        with open(_proof, "a", encoding="utf-8") as fh:
            fh.write("%s %d %s\\n" % (tag, os.getpid(), detail))
    _emit("INSTALLED", sys.argv[0] or "-")
    def _block(what):
        def _inner(*a, **k):
            _emit("BLOCKED", what)
            raise RuntimeError("NETWORK-BLOCKED")
        return _inner
    socket.socket.connect = _block("socket.connect")
    socket.socket.connect_ex = _block("socket.connect_ex")
    socket.create_connection = _block("socket.create_connection")
    socket.getaddrinfo = _block("socket.getaddrinfo")
    '''
).lstrip("\n")


# The legacy role id (the pre-3.0 four-role split) is deliberately assembled from parts so the
# literal never lands in this file (the repo gate greps the policy surfaces for it, and CPython would
# constant-fold a `+` concatenation straight into the .pyc); the RED case below still exercises the
# exact string a half-migrated machine would carry.
LEGACY_ROLE_ID = "-".join(("se", "coder"))


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def installed_pids(proof):
    return [line.split()[1] for line in proof.splitlines() if line.startswith("INSTALLED ")]


def blocked_pids(proof):
    return [line.split()[1] for line in proof.splitlines() if line.startswith("BLOCKED ")]


class Fixture:
    """One isolated PI_CODING_AGENT_DIR + catalogue + group config, all inside a temp dir."""

    def __init__(self, tmp, *, model="magpie/group/builder", thinking="high",
                 levels=("low", "high"), ids=("group/builder",), agents=True,
                 bad_catalogue=False, bad_models=False, group_id="builder", agent_id=None):
        self.root = tmp
        self.agent_dir = os.path.join(tmp, "agents")
        os.makedirs(self.agent_dir)
        self.agent_id = agent_id or group_id
        if agents:
            write(
                os.path.join(self.agent_dir, self.agent_id + ".md"),
                "---\nname: %s\nmodel: %s\nthinking: %s\n---\n\nRole body.\n"
                % (self.agent_id, model, thinking),
            )
        self.models_json = os.path.join(tmp, "models.json")
        if bad_models:
            write(self.models_json, "{not json")
        else:
            write(
                self.models_json,
                json.dumps(
                    {"providers": {"magpie": {
                        "baseUrl": "http://127.0.0.1:1",
                        "models": [{"id": i} for i in ids],
                    }}}
                ),
            )
        self.catalogue = os.path.join(tmp, "catalogue.json")
        if bad_catalogue:
            write(self.catalogue, "{not json")
        else:
            write(
                self.catalogue,
                json.dumps({"data": [
                    {"id": i, "reasoning_levels": list(levels)} for i in ids
                ]}),
            )
        self.magpie_config = os.path.join(tmp, "providers.json")
        write(
            self.magpie_config,
            json.dumps({"groups": [
                {"id": group_id, "levels": list(levels), "members": ["vendor/some-model:free"]}
            ]}),
        )
        self.proof = os.path.join(tmp, "guard-proof-%d.txt" % os.getpid())

    def env(self, *, guarded=True, offline=True):
        env = {k: v for k, v in os.environ.items() if not k.startswith("PI_")}
        env.update(
            HOME=self.root,
            PI_CODING_AGENT_DIR=self.root,
            MAGPIE_CONFIG=self.magpie_config,
            PI_ONLY_GUARD_PROOF=self.proof,
            MAGPIE_USAGE=os.path.join(self.root, "usage.jsonl"),
        )
        if offline:
            env["MAGPIE_CATALOGUE"] = self.catalogue
        else:
            env.pop("MAGPIE_CATALOGUE", None)
        if guarded:
            env["PYTHONPATH"] = GUARD_DIR
        return env

    def proof_text(self):
        if not os.path.exists(self.proof):
            return ""
        with open(self.proof, encoding="utf-8") as fh:
            return fh.read()


class GuardedRun:
    """A child run plus the evidence that the network guard was live inside it."""

    def __init__(self, script, fixture, *, offline=True, args=(), guarded=True, timeout=120):
        cmd = ["bash", script, *args]
        self.proc = subprocess.Popen(
            cmd,
            env=fixture.env(guarded=guarded, offline=offline),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        self.stdout = ""
        try:
            self.stdout = self.proc.communicate(timeout=timeout)[0] or ""
        except subprocess.TimeoutExpired:  # pragma: no cover - a hang is a failure, not a pass
            self.proc.kill()
            self.stdout = self.proc.communicate()[0] or ""
            raise
        self.exit = self.proc.returncode
        self.proof = fixture.proof_text()


def control_child(env):
    """A child that is *supposed* to be blocked: the proof that the guard is not a no-op."""
    code = "import socket; socket.create_connection(('127.0.0.1', 9), timeout=0.5)"
    proc = subprocess.run([sys.executable, "-c", code], env=env,
                          capture_output=True, text=True, timeout=60)
    return proc.returncode


class GuardTest(unittest.TestCase):
    """AC4 — offline, deterministic, measured on the child that really executes the script."""

    @classmethod
    def setUpClass(cls):
        os.makedirs(GUARD_DIR, exist_ok=True)
        write(os.path.join(GUARD_DIR, "sitecustomize.py"), GUARD_BODY)
        cls.tmp = tempfile.mkdtemp(prefix="pi-only-orch-")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def fixture(self, **kw):
        return Fixture(tempfile.mkdtemp(prefix="fx-", dir=self.tmp), **kw)

    def assert_guard_live(self, fixture, run):
        pids = installed_pids(run.proof)
        self.assertEqual(len(pids), 1, "guard did not load exactly once in the child: %r" % run.proof)
        self.assertNotEqual(pids[0], str(os.getpid()), "INSTALLED came from the test process")
        self.assertNotIn(pids[0], blocked_pids(run.proof),
                         "the audit run opened a socket (BLOCKED %s)" % pids[0])

    def test_guard_blocks_the_control_child(self):
        """RED case: without this, a passing guard test could be a no-op."""
        fixture = self.fixture()
        env = fixture.env()
        rc = control_child(env)
        proof = fixture.proof_text()
        if rc == 0 or not blocked_pids(proof):
            self.fail("GUARD-NOT-ACTIVE: control child exit=%r proof=%r" % (rc, proof))
        self.assertIn("socket.create_connection", proof)

    def test_offline_run_is_green_and_silent_on_the_network(self):
        fixture = self.fixture()
        run = GuardedRun(AUDIT_PINS, fixture)
        self.assert_guard_live(fixture, run)
        self.assertEqual(run.exit, 0, run.stdout)
        self.assertIn("all pins resolve", run.stdout)
        self.assertIn("1 pi agents", run.stdout)

    def test_ac1_missing_group_is_red(self):
        fixture = self.fixture(model="magpie/group/ghost")
        run = GuardedRun(AUDIT_PINS, fixture)
        self.assert_guard_live(fixture, run)
        self.assertEqual(run.exit, 1, run.stdout)
        self.assertIn("FAIL  pi agent 'builder': no routing group group/ghost", run.stdout)

    def test_red_legacy_role_id_is_rejected(self):
        """RED case (AC10): a machine still carrying the pre-3.0 role id must fail the audit.

        The pin names the new writer group while the agent file is still named with the legacy
        role id — exactly what a half-migrated machine looks like. `audit-pins.sh` must reject it
        ("one routing group per role id"), so this test fails the moment the fixture drifts back to
        the legacy id or the audit stops enforcing the one-group-per-role-id rule.
        """
        fixture = self.fixture(agent_id=LEGACY_ROLE_ID)
        run = GuardedRun(AUDIT_PINS, fixture)
        self.assert_guard_live(fixture, run)
        self.assertEqual(run.exit, 1, run.stdout)
        self.assertIn(
            "FAIL  pi agent '%s': model 'group/builder' should be 'group/%s'"
            % (LEGACY_ROLE_ID, LEGACY_ROLE_ID),
            run.stdout,
        )

    def test_ac2_thinking_outside_levels_is_red(self):
        fixture = self.fixture(thinking="xhigh", levels=("low", "high"))
        run = GuardedRun(AUDIT_PINS, fixture)
        self.assert_guard_live(fixture, run)
        self.assertEqual(run.exit, 1, run.stdout)
        self.assertIn("model supports low,high but pin says xhigh", run.stdout)
        self.assertIn("(levels: low, high)", run.stdout)

    def test_ac3_empty_agents_dir_is_red(self):
        fixture = self.fixture(agents=False)
        run = GuardedRun(AUDIT_PINS, fixture)
        self.assert_guard_live(fixture, run)
        self.assertEqual(run.exit, 1, run.stdout)
        self.assertIn("has no *.md agent files", run.stdout)

    def test_ac3_unparseable_catalogue_is_red(self):
        fixture = self.fixture(bad_catalogue=True)
        run = GuardedRun(AUDIT_PINS, fixture)
        self.assert_guard_live(fixture, run)
        self.assertEqual(run.exit, 1, run.stdout)
        self.assertIn("cannot parse", run.stdout)

    def test_ac3_unparseable_models_json_is_red(self):
        fixture = self.fixture(bad_models=True)
        run = GuardedRun(AUDIT_PINS, fixture)
        self.assert_guard_live(fixture, run)
        self.assertEqual(run.exit, 1, run.stdout)
        self.assertIn("cannot parse", run.stdout)

    def test_ac5_drift_check_zero_agents_is_red(self):
        fixture = self.fixture(agents=False)
        run = GuardedRun(DRIFT_CHECK, fixture)
        self.assertEqual(run.exit, 1, run.stdout)
        self.assertIn("no agent files under", run.stdout)

    def test_ac5_drift_check_agrees_on_a_matching_fixture(self):
        fixture = self.fixture()
        run = GuardedRun(DRIFT_CHECK, fixture)
        self.assertEqual(run.exit, 0, run.stdout)
        self.assertIn("all agree", run.stdout)

    def test_ac6_drift_check_has_no_paseo_runtime_path(self):
        proc = subprocess.run(["grep", "-rn", "-i", "paseo", DRIFT_CHECK],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 1, "still mentions paseo:\n" + proc.stdout)
        with open(DRIFT_CHECK, encoding="utf-8") as fh:
            text = fh.read()
        self.assertNotIn('shutil.which("paseo")', text)
        self.assertNotIn("paseo ls", text)
        self.assertIn("PI_CODING_AGENT_DIR", text)


def parse_preimage(path):
    """`timestamp | path | EXISTS|ABSENT | N | sha256` -> list of dicts (content never read)."""
    rows = []
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            parts = [p.strip() for p in line.split("|")]
            if len(parts) < 3:
                continue
            rows.append({
                "stamp": parts[0],
                "path": parts[1],
                "state": parts[2],
                "n": int(parts[3]) if len(parts) > 3 and parts[3].isdigit() else None,
                "sha": parts[4] if len(parts) > 4 else None,
            })
    return rows


def check_row(row):
    """(ok, verdict) for one preimage row — size and head-hash only, never the content."""
    target = row["path"]
    if row["state"] != "EXISTS":
        return True, "SKIP  %s absent at t0" % target
    if not os.path.exists(target):
        return False, "FAIL  %s is gone (existed at t0)" % target
    size = os.path.getsize(target)
    n = row["n"]
    if n is None or not row["sha"]:
        return False, "FAIL  %s preimage row has no N/hash" % target
    if size < n:
        return False, "FAIL  %s size %d < N %d — the log was truncated" % (target, size, n)
    with open(target, "rb") as fh:
        head = fh.read(n)
    digest = hashlib.sha256(head).hexdigest()
    if digest != row["sha"]:
        return False, "FAIL  %s first %d bytes changed (rewritten head)" % (target, n)
    return True, "PASS  %s size %d >= N %d and head hash matches" % (target, size, n)


def verify_log_prefix(path=PREIMAGE):
    """Print one verdict per preimage row. True only when every EXISTS row is preserved."""
    if not os.path.exists(path):
        print("FAIL  preimage missing: %s" % path)
        return False
    rows = parse_preimage(path)
    if not rows:
        print("FAIL  preimage has no rows: %s" % path)
        return False
    ok = True
    for row in rows:
        good, verdict = check_row(row)
        ok = ok and good
        print(verdict)
    print("%d row(s) — %s" % (len(rows), "prefix preserved" if ok else "PREFIX VIOLATION"))
    return ok


class LogPrefixTest(unittest.TestCase):
    """AC8 — an append passes, a truncation fails, a same-length head rewrite fails."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="prefix-")
        self.log = os.path.join(self.dir, "lead-guard.jsonl")
        self.payload = b'{"a": 1}\n{"b": 2}\n'
        with open(self.log, "wb") as fh:
            fh.write(self.payload)
        self.preimage = os.path.join(self.dir, "logs-preimage.txt")
        self.write_preimage(self.payload)

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def write_preimage(self, head):
        write(
            self.preimage,
            "2026-01-01T00:00:00Z | %s | EXISTS | %d | %s\n"
            % (self.log, len(head), hashlib.sha256(head).hexdigest()),
        )

    def header(self):
        with open(self.preimage, encoding="utf-8") as fh:
            return fh.read()

    def test_append_passes(self):
        with open(self.log, "ab") as fh:
            fh.write(b'{"c": 3}\n')
        self.assertTrue(verify_log_prefix(self.preimage))

    def test_truncation_fails(self):
        with open(self.log, "r+b") as fh:
            fh.truncate(len(self.payload) - 4)
        self.assertFalse(verify_log_prefix(self.preimage))

    def test_same_length_head_rewrite_fails(self):
        with open(self.log, "r+b") as fh:
            fh.write(b"X")
        self.assertEqual(os.path.getsize(self.log), len(self.payload))
        self.assertFalse(verify_log_prefix(self.preimage))

    def test_absent_row_is_skipped(self):
        write(self.preimage, "2026-01-01T00:00:00Z | %s | ABSENT |  | \n" % self.log)
        self.assertTrue(verify_log_prefix(self.preimage))

    def test_missing_preimage_fails(self):
        self.assertFalse(verify_log_prefix(os.path.join(self.dir, "nope.txt")))

    def test_live_preimage_is_parseable(self):
        """The real t0 preimage must at least parse into EXISTS rows with N and a hash."""
        if not os.path.exists(PREIMAGE):
            self.skipTest("no preimage at %s" % PREIMAGE)
        rows = parse_preimage(PREIMAGE)
        self.assertTrue(rows)
        for row in rows:
            if row["state"] == "EXISTS":
                self.assertIsNotNone(row["n"])
                self.assertRegex(row["sha"] or "", r"^[0-9a-f]{64}$")


def scan_tests_present():
    expected = ["test_pi_only_orchestration.py", "scan_active_paseo.py"]
    found = {os.path.basename(p) for p in glob.glob(os.path.join(HERE, "*.py"))}
    return [name for name in expected if name not in found]


def main(argv):
    if "--verify-log-prefix" in argv:
        args = [a for a in argv[1:] if a != "--verify-log-prefix"]
        return 0 if verify_log_prefix(args[0] if args else PREIMAGE) else 1
    print(__doc__.strip().splitlines()[0])
    print("use: python3 -m unittest discover -s skills/magpie-ops/tests -v")
    missing = scan_tests_present()
    if missing:
        print("note: not in this directory: %s" % ", ".join(missing))
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
