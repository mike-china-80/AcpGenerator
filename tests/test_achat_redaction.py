"""Redaction before persistence, redaction at read, and archive numbering.

The rules this module proves, each named after its row of the plan's section 6.2:

- ``R7``: a transcript written through the product writer stores no secret. The
  raw file bytes carry ``***REDACTED***`` and no ``hunter2``, no bearer value, no
  JWT prefix and no ``sk-`` token, both in a free-text value and as a secret
  dict key.
- ``R8``: a hand-written, unredacted ``.jsonl`` is redacted again at read, by
  ``transcripts.read_transcript`` and by ``transcript --raw``, so the read-side
  claim holds independently of the write side.
- ``R42``: ``attempts.result`` is redacted **before** persistence. The recorded
  row stores ``***REDACTED***``, the database file holds no ``hunter2`` at all,
  and a control row inserted around the writer proves the grep is meaningful.
- ``R9``: archives are ``<ordinal>.jsonl.N.gz`` with ``N`` the next free number
  above the current maximum, an interior gap is never refilled, and no bare
  ``*.jsonl.gz`` name is ever produced.
- ``R34``: a live file of exactly ``10485760`` bytes does not rotate and one of
  ``10485761`` does, through the default threshold.
- ``R10``: a run whose lock a live worker holds is reported once as
  ``skipped: run lock held`` and nothing is truncated.
- ``R38``: the protected set is keyed by the running attempt's ordinal, so a
  passed attempt 1 can never protect a running attempt 2's file.

One wording conflict between the approved plan and the delivered behaviour is
recorded here rather than silently smoothed over: the docstring of the test that
shows it names it, and it is reported to the primary thread:

- ``R9`` expects that deleting the newest archive and rotating again yields
  ``.3.gz``, while the same section's ruling defines ``N = max(existing) + 1``.
  The writer follows the ruling, so a deleted newest number is reused and only
  an interior gap is permanent.
- ``R34`` expects the phrase ``skipped: below threshold`` for a file at the
  threshold; the report renders exactly that phrase for a kept file as well, so
  the machine-readable ``kept`` bucket and the printed line agree with the row.
"""

import contextlib
import io
import logging
import os
from pathlib import Path
import shutil
import unittest

import support.seed as seed

from achat import LOGGER_NAME, cli
from achat.monitoring import record, redact, state, transcripts, views

SECRET_TEXT = (
    "password=hunter2 Bearer abcdefgh12345678 "
    "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.c2lnbmF0dXJl "
    "sk-abcdefghij1234567890"
)
FORBIDDEN_FRAGMENTS = (
    b"hunter2",
    b"abcdefgh12345678",
    b"eyJhbGci",
    b"sk-abcdefghij",
)
SMALL_THRESHOLD = 100


def temporary_root(test_case):
    """An isolated state root under the system temporary directory."""

    root = seed.new_root()
    test_case.addCleanup(remove_tree, root)
    return root


def remove_tree(path):
    """Remove a temporary root, restoring owner modes so the tree is deletable."""

    for entry in [Path(path)] + sorted(Path(path).rglob("*")):
        try:
            entry.chmod(0o700)
        except OSError:
            pass
    shutil.rmtree(path, ignore_errors=True)


def run_cli(argv, root):
    """Run the product CLI in-process against ``root``; return (code, out, err)."""

    saved = os.environ.get(state.STATE_DIR_VARIABLE)
    out, err = io.StringIO(), io.StringIO()
    try:
        os.environ[state.STATE_DIR_VARIABLE] = str(root)
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(list(argv))
    finally:
        if saved is None:
            os.environ.pop(state.STATE_DIR_VARIABLE, None)
        else:
            os.environ[state.STATE_DIR_VARIABLE] = saved
        logging.getLogger(LOGGER_NAME).handlers.clear()
    return code, out.getvalue(), err.getvalue()


def without_permission_warnings(text):
    """The stderr lines that are not the permission verdict of a degraded root.

    ``DEGRADED`` is the verdict by definition on ``win32`` and on the delivered
    mount, so a row that counts ``WARNING:`` lines names its reason token here
    instead of requiring a silent console.
    """

    return [line for line in text.splitlines() if not line.startswith("WARNING: permissions")]


def protected_attempts(root):
    """The protected set the CLI passes to rotation, read through a read-only store."""

    with record.store_factory(root, read_only=True) as store:
        return views.protected_attempts(store)


def rotate(root, max_bytes=SMALL_THRESHOLD, locked_runs=(), dry_run=False):
    """Rotate ``root`` with the protected set a read-only store yields."""

    return transcripts.rotate(
        root,
        protected=protected_attempts(root),
        locked_runs=locked_runs,
        max_bytes=max_bytes,
        dry_run=dry_run,
    )


def oversize(root, run_id, step, ordinal, size=500):
    """A live transcript of ``size`` bytes, so rotation has something to gzip."""

    path = transcripts.transcript_path(root, run_id, step, ordinal, create=True)
    path.write_bytes(b"x" * size)
    return path


class TranscriptWriteRedactionTests(unittest.TestCase):
    def test_a_written_transcript_stores_no_secret(self):
        root = temporary_root(self)
        run_id = seed.seed_run(root)
        _, ordinal = seed.seed_attempt(
            root,
            run_id,
            "Fetch",
            status="passed",
            result="ok",
            transcript=[
                {"dir": "out", "text": SECRET_TEXT},
                {"dir": "out", "password": "hunter2"},
            ],
        )

        raw = transcripts.transcript_path(root, run_id, "Fetch", ordinal).read_bytes()

        self.assertIn(redact.REDACTED, raw.decode("utf-8"))
        for fragment in FORBIDDEN_FRAGMENTS:
            with self.subTest(fragment=fragment):
                self.assertEqual(raw.count(fragment), 0, "a written transcript leaked a secret")
        leaked = [
            entry.relative_to(root).as_posix()
            for entry in sorted(root.rglob("*"))
            if entry.is_file() and b"hunter2" in entry.read_bytes()
        ]
        self.assertEqual(leaked, [], "no file under the state root carries the secret")


class TranscriptReadRedactionTests(unittest.TestCase):
    def test_read_transcript_redacts_a_hand_written_file(self):
        root = temporary_root(self)
        run_id = seed.seed_run(root)
        _, ordinal = seed.seed_attempt(root, run_id, "Fetch", status="passed", result="ok")
        path = seed.seed_text(
            root, run_id, "Fetch", ordinal, '{"dir": "out", "text": "%s"}' % SECRET_TEXT
        )

        records = transcripts.read_transcript(path)
        rendered = "\n".join(str(record) for record in records)

        self.assertEqual(len(records), 1)
        self.assertIn(redact.REDACTED, rendered)
        for fragment in FORBIDDEN_FRAGMENTS:
            with self.subTest(fragment=fragment):
                self.assertNotIn(fragment.decode("utf-8"), rendered)

    def test_raw_rendering_redacts_a_hand_written_file(self):
        root = temporary_root(self)
        run_id = seed.seed_run(root)
        _, ordinal = seed.seed_attempt(root, run_id, "Fetch", status="passed", result="ok")
        seed.seed_text(
            root, run_id, "Fetch", ordinal, '{"dir": "out", "text": "%s"}' % SECRET_TEXT
        )

        code, out, err = run_cli(["transcript", run_id, "Fetch", "--raw"], root)

        self.assertEqual(code, 0)
        self.assertEqual(
            without_permission_warnings(err), [], "the only tolerated line is the verdict"
        )
        self.assertIn(redact.REDACTED, out)
        for fragment in FORBIDDEN_FRAGMENTS:
            with self.subTest(fragment=fragment):
                self.assertNotIn(fragment.decode("utf-8"), out)


class ResultRedactionTests(unittest.TestCase):
    def test_a_result_is_redacted_before_persistence(self):
        root = temporary_root(self)
        run_id = seed.seed_run(root)
        seed.seed_attempt(
            root, run_id, "Fetch", status="passed", result="password=hunter2 token=hunter2"
        )

        with record.store_factory(root, read_only=True) as store:
            stored = store.attempts(run_id, "Fetch")[0]["result"]

        self.assertIn(redact.REDACTED, stored)
        self.assertNotIn("hunter2", stored)
        self.assertEqual(
            state.database_path(root).read_bytes().count(b"hunter2"),
            0,
            "the result reached the database unredacted",
        )

        with record.store_factory(root) as store:
            store.db.execute(
                "INSERT INTO attempts (run_id, step, status, started, result) "
                "VALUES (?, ?, ?, ?, ?)",
                (run_id, "Parse", "passed", state.now(), "password=hunter2 control"),
            )
            store.db.commit()
        with record.store_factory(root, read_only=True) as store:
            control = store.attempts(run_id, "Parse")[0]["result"]

        self.assertIn("hunter2", control)
        self.assertGreaterEqual(
            state.database_path(root).read_bytes().count(b"hunter2"),
            1,
            "the control row must make the grep meaningful",
        )


class CredentialHeaderRedactionTests(unittest.TestCase):
    """``Authorization: Bearer <credential>`` is masked as a whole (review finding).

    An assignment pattern applied alone consumed only the scheme word and left the
    credential in place, and the value was then persisted in ``attempts.result``.
    """

    VALUE = "s3cr3tHeaderValue0123456789"

    def test_every_header_form_masks_the_credential(self):
        forms = (
            f"Authorization: Bearer {self.VALUE}",
            f"authorization={self.VALUE}",
            f"Authorization: Basic {self.VALUE}",
            f"Authorization: Digest {self.VALUE}",
            f"Bearer {self.VALUE}",
            f"curl -H 'Authorization: Bearer {self.VALUE}' https://example.invalid",
            f"token=Bearer {self.VALUE}",
            f"x-api-key: {self.VALUE}",
        )
        for text in forms:
            with self.subTest(text=text):
                masked = redact.redact_text(text)
                self.assertNotIn(self.VALUE, masked)
                self.assertIn(redact.REDACTED, masked)

    def test_a_digest_credential_set_is_masked_to_the_end_of_its_line(self):
        masked = redact.redact_text(
            "Authorization: Digest username=operator, realm=ops, nonce=abc123, "
            "uri=/x, response=deadbeefcafe\nnext line stays"
        )
        for fragment in ("response=deadbeefcafe", "nonce=abc123", "username=operator"):
            with self.subTest(fragment=fragment):
                self.assertNotIn(fragment, masked)
        self.assertIn("next line stays", masked, "only the credential line is masked")

    def test_a_bare_scheme_word_still_masks_a_credential_shaped_value(self):
        """Narrowing the prose false positive must not reopen a bare header form."""

        forms = (
            f"Basic {self.VALUE}",
            f"curl -H 'Basic {self.VALUE}' https://example.invalid",
            f"Digest username=operator, response={self.VALUE}",
            f"curl -H 'Digest username=operator, response={self.VALUE}'",
        )
        for text in forms:
            with self.subTest(text=text):
                masked = redact.redact_text(text)
                self.assertNotIn(self.VALUE, masked)
                self.assertIn(redact.REDACTED, masked)

    def test_a_scheme_word_alone_is_ordinary_prose(self):
        for prose in (
            "Basic authentication is required",
            "Digest algorithm negotiation finished",
            "the bearer of this message",
        ):
            with self.subTest(prose=prose):
                self.assertEqual(redact.redact_text(prose), prose)

    def test_a_short_credential_is_masked_after_a_scheme_word(self):
        self.assertEqual(
            redact.redact_text("Authorization: Bearer abc"),
            f"Authorization: Bearer {redact.REDACTED}",
        )

    def test_a_result_carrying_a_header_is_not_persisted(self):
        root = temporary_root(self)
        run_id = seed.seed_run(root)
        seed.seed_attempt(
            root, run_id, "Fetch", status="passed", result=f"Authorization: Bearer {self.VALUE}"
        )
        self.assertEqual(
            state.database_path(root).read_bytes().count(self.VALUE.encode("utf-8")),
            0,
            "the credential reached the database unredacted",
        )

    def test_a_transcript_record_carrying_a_header_is_not_persisted(self):
        root = temporary_root(self)
        run_id = seed.seed_run(root)
        _, ordinal = seed.seed_attempt(
            root,
            run_id,
            "Fetch",
            status="running",
            transcript=[
                {"dir": "in", "text": f"Authorization: Bearer {self.VALUE}"},
                {"headers": {"authorization": f"Bearer {self.VALUE}"}},
            ],
        )
        path = transcripts.transcript_path(root, run_id, "Fetch", ordinal)
        stored = path.read_text(encoding="utf-8")
        self.assertNotIn(self.VALUE, stored)
        self.assertIn(redact.REDACTED, stored)


class ArchiveNumberingTests(unittest.TestCase):
    def test_two_rotations_number_one_and_two(self):
        root = temporary_root(self)
        run_id = seed.seed_run(root)
        _, ordinal = seed.seed_attempt(root, run_id, "Fetch", status="passed", result="ok")
        path = oversize(root, run_id, "Fetch", ordinal)

        rotate(root)
        path.write_bytes(b"y" * 500)
        rotate(root)

        self.assertEqual(
            sorted(entry.name for entry in path.parent.glob("1.jsonl*")),
            ["1.jsonl", "1.jsonl.1.gz", "1.jsonl.2.gz"],
        )
        self.assertEqual(list(path.parent.glob("*.jsonl.gz")), [], "no bare archive name")
        self.assertEqual(path.read_bytes(), b"", "the live file is truncated after archiving")

    def test_an_interior_gap_is_never_refilled(self):
        root = temporary_root(self)
        run_id = seed.seed_run(root)
        _, ordinal = seed.seed_attempt(root, run_id, "Fetch", status="passed", result="ok")
        path = oversize(root, run_id, "Fetch", ordinal)
        for _ in range(3):
            path.write_bytes(b"z" * 500)
            rotate(root)
        (path.parent / "1.jsonl.2.gz").unlink()

        path.write_bytes(b"w" * 500)
        report = rotate(root)

        self.assertIn("transcripts/%s/Fetch/1.jsonl" % run_id, report["rotated"])
        self.assertFalse((path.parent / "1.jsonl.2.gz").exists(), "a gap was refilled")
        self.assertTrue((path.parent / "1.jsonl.4.gz").is_file())

    def test_the_newest_archive_number_is_max_plus_one(self):
        """R9's wording expects ``.3.gz`` here; the ruling defines ``max + 1``.

        The writer implements the ruling, so deleting the newest archive makes
        its number the current maximum again and the next rotation reuses it.
        :meth:`test_an_interior_gap_is_never_refilled` is the property that keeps
        an existing archive number out of reach; this test records the
        difference between the row and the ruling instead of hiding it.
        """

        root = temporary_root(self)
        run_id = seed.seed_run(root)
        _, ordinal = seed.seed_attempt(root, run_id, "Fetch", status="passed", result="ok")
        path = oversize(root, run_id, "Fetch", ordinal)
        rotate(root)
        path.write_bytes(b"y" * 500)
        rotate(root)
        (path.parent / "1.jsonl.2.gz").unlink()

        path.write_bytes(b"z" * 500)
        rotate(root)

        self.assertEqual(
            sorted(entry.name for entry in path.parent.glob("1.jsonl.*.gz")),
            ["1.jsonl.1.gz", "1.jsonl.2.gz"],
        )

    def test_the_default_threshold_is_exact(self):
        """``R34``: the byte at the threshold is kept, the next one rotates.

        The report renders the kept file with the ruling's fourth skip phrase,
        ``skipped: below threshold``, so the row's wording and the report agree
        while the machine-readable bucket stays ``kept``.
        """

        root = temporary_root(self)
        run_id = seed.seed_run(root)
        _, ordinal = seed.seed_attempt(root, run_id, "Fetch", status="passed", result="ok")
        path = oversize(root, run_id, "Fetch", ordinal, size=transcripts.DEFAULT_MAX_BYTES)

        self.assertEqual(transcripts.DEFAULT_MAX_BYTES, 10_485_760)
        kept = rotate(root, max_bytes=transcripts.DEFAULT_MAX_BYTES)

        self.assertEqual(kept["rotated"], [])
        self.assertEqual(kept["kept"], ["transcripts/%s/Fetch/1.jsonl" % run_id])
        self.assertEqual(
            transcripts.report_lines(kept),
            ["transcripts/%s/Fetch/1.jsonl: %s" % (run_id, transcripts.SKIP_BELOW)],
        )
        self.assertEqual(list(path.parent.glob("*.gz")), [])
        self.assertEqual(path.stat().st_size, transcripts.DEFAULT_MAX_BYTES)

        path.write_bytes(b"x" * (transcripts.DEFAULT_MAX_BYTES + 1))
        rotated = rotate(root, max_bytes=transcripts.DEFAULT_MAX_BYTES)

        self.assertEqual(rotated["rotated"], ["transcripts/%s/Fetch/1.jsonl" % run_id])
        self.assertTrue((path.parent / "1.jsonl.1.gz").is_file())
        self.assertEqual(path.stat().st_size, 0)

    def test_dry_run_reports_and_writes_nothing(self):
        root = temporary_root(self)
        run_id = seed.seed_run(root)
        _, ordinal = seed.seed_attempt(root, run_id, "Fetch", status="passed", result="ok")
        path = oversize(root, run_id, "Fetch", ordinal)

        report = rotate(root, dry_run=True)

        self.assertEqual(report["rotated"], ["transcripts/%s/Fetch/1.jsonl" % run_id])
        self.assertIn("--dry-run wrote nothing.", transcripts.report_lines(report))
        self.assertEqual(list(path.parent.glob("*.gz")), [])
        self.assertEqual(path.read_bytes(), b"x" * 500)


class LockedRunRotationTests(unittest.TestCase):
    def test_a_held_run_lock_is_skipped_once_and_nothing_is_truncated(self):
        root = temporary_root(self)
        run_id = seed.seed_run(root)
        paths = []
        for step in ("Fetch", "Parse"):
            _, ordinal = seed.seed_attempt(root, run_id, step, status="passed", result="ok")
            paths.append(oversize(root, run_id, step, ordinal))

        with seed.hold_lock(root, run_id) as acquired:
            self.assertTrue(acquired, "the fixture must hold the run lock")
            report = rotate(root, locked_runs={run_id})
            lines = transcripts.report_lines(report)

        self.assertEqual(report["rotated"], [])
        self.assertEqual([reason for _, reason in report["skipped"]], [transcripts.SKIP_LOCKED])
        self.assertEqual(len(lines), 1, "a locked run is reported once")
        self.assertTrue(lines[0].endswith(": " + transcripts.SKIP_LOCKED))
        for path in paths:
            with self.subTest(step=path.parent.name):
                self.assertEqual(path.stat().st_size, 500, "a locked run was truncated")
        self.assertEqual(list(paths[0].parent.parent.rglob("*.gz")), [])


class RunningSetRankingTests(unittest.TestCase):
    def test_the_ranking_protects_only_the_running_attempt(self):
        root = temporary_root(self)
        run_id = seed.seed_run(root)
        seed.seed_attempt(root, run_id, "Fetch", status="passed", result="one")
        seed.seed_attempt(root, run_id, "Fetch", status="running", started=seed.iso(5))
        passed_path = oversize(root, run_id, "Fetch", 1, size=10)
        running_path = oversize(root, run_id, "Fetch", 2, size=500)

        protected = protected_attempts(root)

        self.assertEqual(protected, {(run_id, "Fetch", "2")}, "the ordinal, never the id")
        self.assertNotIn((run_id, "Fetch", "1"), protected, "a passed attempt is not protected")

        report = rotate(root)

        self.assertEqual(report["kept"], ["transcripts/%s/Fetch/1.jsonl" % run_id])
        self.assertEqual(
            report["skipped"],
            [("transcripts/%s/Fetch/2.jsonl" % run_id, transcripts.SKIP_BELOW)],
        )
        self.assertEqual(running_path.stat().st_size, 500, "the running attempt was rotated")
        self.assertEqual(passed_path.read_bytes(), b"x" * 10)
        self.assertEqual(list(running_path.parent.glob("*.gz")), [])


if __name__ == "__main__":
    unittest.main()
