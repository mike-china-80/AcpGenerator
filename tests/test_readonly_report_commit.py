"""R-OG-98 (L11): a read-only step never leaves the delivery blocked.

Red-first (P2-tests), item 4 of run 804a21a90a58. The review and validate steps run
read-only with git denied, so the report each writes
(``docs/plans/run-<id>-review.md``, ``-validate.md``) stays untracked and the delivery of
run 1027f6f3c9ed was refused. The console commits **only** that step's report path after the
step passes, by an explicit path (never ``git add -A``), with the run id validated as hex.
When it cannot, the refusal lists the files, the step that wrote each and the one command.

The new console function is ``delivery.record_report(workspace, run, step, status,
git_fn=None, log=print)``, beside ``record_plan`` and ``record_reservation``. Real git
repositories; nothing about git is stubbed except the one injected failure.
"""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from orchestration import delivery

RUN_ID = "0123456789ab"
REPORTS = {"review": f"docs/plans/run-{RUN_ID}-review.md", "validate": f"docs/plans/run-{RUN_ID}-validate.md"}


def git(repo, *args):
    done = subprocess.run(
        ["git", "-c", "user.name=T", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", *args],
        cwd=repo, capture_output=True, text=True, check=True)
    return done.stdout.strip()


class Base(unittest.TestCase):
    def setUp(self):
        self.directory = Path(tempfile.mkdtemp(prefix="acp-report-"))
        self.addCleanup(shutil.rmtree, self.directory, True)
        self.origin = self.directory / "origin.git"
        self.repo = self.directory / "repo"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.origin)], check=True)
        self.repo.mkdir()
        git(self.repo, "init", "-q", "-b", "main")
        # The delivery's own merge commit needs an identity whatever the host configures.
        git(self.repo, "config", "user.name", "Synthetic")
        git(self.repo, "config", "user.email", "s@example.invalid")
        (self.repo / "AGENTS.md").write_text("# AGENTS.md\n", encoding="utf-8")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "base")
        git(self.repo, "remote", "add", "origin", str(self.origin))
        git(self.repo, "push", "-q", "origin", "main")
        git(self.repo, "remote", "set-head", "origin", "main")
        git(self.repo, "checkout", "-q", "-b", "task/v9")
        (self.repo / "work.txt").write_text("work\n", encoding="utf-8")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "work")
        self.run = {"id": RUN_ID, "phase": "dev", "request": "r"}
        self.logs = []

    def write(self, relative, text="report\n"):
        path = self.repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def porcelain(self):
        return git(self.repo, "status", "--porcelain", "--untracked-files=all").splitlines()

    def record(self, step, status="passed", **options):
        return delivery.record_report(self.repo, self.run, step, status, log=self.logs.append, **options)


class TheConsoleCommitsTheReport(Base):
    def test_a_passed_review_leaves_a_clean_tree_and_the_report_is_committed(self):
        self.write(REPORTS["review"])
        self.record("review")
        self.assertEqual(self.porcelain(), [])
        self.assertIn(REPORTS["review"], git(self.repo, "show", "--name-only", "--format=", "HEAD"))

    def test_the_validate_report_is_committed_the_same_way(self):
        self.write(REPORTS["validate"])
        self.record("validate")
        self.assertEqual(self.porcelain(), [])

    def test_only_the_step_report_is_committed_nothing_else(self):
        self.write(REPORTS["review"])
        self.write("stray.txt", "not mine\n")
        self.write(REPORTS["validate"])
        self.record("review")
        self.assertEqual(sorted(self.porcelain()), sorted([f"?? {REPORTS['validate']}", "?? stray.txt"]))
        self.assertEqual(git(self.repo, "show", "--name-only", "--format=", "HEAD"), REPORTS["review"])

    def test_a_failed_step_commits_nothing(self):
        self.write(REPORTS["review"])
        self.record("review", status="failed")
        self.assertEqual(self.porcelain(), [f"?? {REPORTS['review']}"])

    def test_a_step_that_writes_no_report_is_a_no_op(self):
        before = git(self.repo, "rev-parse", "HEAD")
        self.record("review")
        self.assertEqual(git(self.repo, "rev-parse", "HEAD"), before)

    def test_a_step_that_is_not_read_only_has_no_report_to_commit(self):
        self.write("docs/plans/run-0123456789ab-plan.md")
        before = git(self.repo, "rev-parse", "HEAD")
        self.record("implement")
        self.assertEqual(git(self.repo, "rev-parse", "HEAD"), before)

    def test_off_a_task_branch_nothing_is_committed(self):
        git(self.repo, "checkout", "-q", "main")
        self.write(REPORTS["review"])
        self.record("review")
        self.assertEqual(self.porcelain(), [f"?? {REPORTS['review']}"])

    def test_a_run_id_that_is_not_hex_is_refused_and_no_command_is_built_from_it(self):
        for bad in ("../x", "a b", "--all", "abc;rm", "", "XYZ"):
            with self.subTest(bad):
                self.write("evil.md")
                before = git(self.repo, "rev-parse", "HEAD")
                delivery.record_report(self.repo, {"id": bad}, "review", "passed", log=self.logs.append)
                self.assertEqual(git(self.repo, "rev-parse", "HEAD"), before)
                self.assertIn("?? evil.md", self.porcelain())

    def test_the_command_never_uses_add_all(self):
        seen = []

        def spy(workspace, *args, check=True):
            seen.append(args)
            return delivery.default_git(workspace, *args, check=check)

        self.write(REPORTS["review"])
        self.record("review", git_fn=spy)
        adds = [args for args in seen if args and args[0] == "add"]
        self.assertTrue(adds)
        for args in adds:
            self.assertIn("--", args)
            self.assertNotIn("-A", args)
            self.assertNotIn(".", args)
            self.assertNotIn("--all", args)

    def test_a_commit_that_fails_does_not_fail_the_step_and_says_so(self):
        def refusing(workspace, *args, check=True):
            if args and args[0] == "commit":
                raise delivery.DeliveryError("git denied")
            return delivery.default_git(workspace, *args, check=check)

        self.write(REPORTS["review"])
        self.record("review", git_fn=refusing)  # must not raise
        self.assertTrue(any("review" in line and "not" in line for line in self.logs), self.logs)


class TheDeliverySucceeds(Base):
    def test_a_stub_review_that_writes_its_report_and_cannot_commit_delivers(self):
        self.write(REPORTS["review"])
        self.record("review")  # the console, not the step, commits
        delivered = delivery.deliver(self.repo, push=True, log=self.logs.append)
        self.assertTrue(delivered)
        self.assertEqual(git(self.repo, "ls-remote", "origin", "main").split()[0], delivered)


class TheUncleanTreeRefusalIsActionable(Base):
    def refusal(self):
        with self.assertRaises(delivery.DeliveryError) as caught:
            delivery.deliver(self.repo, push=False, log=self.logs.append)
        return str(caught.exception)

    def test_the_refusal_lists_the_files_the_writing_step_and_the_one_command(self):
        self.write(REPORTS["review"])
        self.write(REPORTS["validate"])
        message = self.refusal()
        for part in (REPORTS["review"], REPORTS["validate"], "review", "validate"):
            self.assertIn(part, message)
        self.assertEqual(message.count("git commit"), 1, "one command that commits them all")
        self.assertIn(f"git add -- {REPORTS['review']} {REPORTS['validate']}", message)

    def test_the_command_never_names_a_hostile_or_a_non_report_file(self):
        porcelain = "?? x;calc.exe\n?? $(id).md\n?? .env\n?? a&b\n?? " + REPORTS["review"] + "\n"
        message = delivery.unclean_tree_refusal(porcelain)
        command = next(line for line in message.splitlines() if "git add" in line)
        for bad in ("calc", "$(", ".env", "&b"):
            self.assertNotIn(bad, command)
        self.assertIn(REPORTS["review"], command)

    def test_a_token_in_a_report_is_not_committed(self):
        token = "ghp_" + "A1b2C3d4" * 5
        self.write(REPORTS["review"], f"quoted {token}\n")
        self.record("review")
        self.assertEqual(self.porcelain(), [])
        self.assertNotIn(token, git(self.repo, "show", "HEAD:" + REPORTS["review"]))

    def test_a_file_that_is_not_a_report_is_listed_without_a_step(self):
        self.write("stray.txt")
        message = self.refusal()
        self.assertIn("stray.txt", message)
        self.assertRegex(message, r"(?i)uncommitted")


if __name__ == "__main__":
    unittest.main()
