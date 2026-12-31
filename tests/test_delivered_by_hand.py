"""R-OG-97 (L10): a delivery done outside the console is recorded, never "delivery failed".

Red-first (P2-tests), item 3 of run 804a21a90a58. Seen on run 1027f6f3c9ed (v2.9.9): merged
and tagged by hand, it still read "completed, delivery failed". The state is derived from
git (``git merge-base --is-ancestor`` of the waiting commit and the default branch), never
from a value the run supplies. Real temporary git repositories, no stub of git.
"""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from orchestration import delivery, views
from orchestration.state import Store
from orchestration.web import views_json

BY_HAND = "completed, delivered by hand"
FAILED = "completed, delivery failed"


def git(repo, *args):
    done = subprocess.run(
        ["git", "-c", "user.name=T", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
         *args], cwd=repo, capture_output=True, text=True, check=True)
    return done.stdout.strip()


class Base(unittest.TestCase):
    def setUp(self):
        self.repo = Path(tempfile.mkdtemp(prefix="acp-byhand-"))
        self.addCleanup(shutil.rmtree, self.repo, True)
        git(self.repo, "init", "-q", "-b", "main")
        (self.repo / "AGENTS.md").write_text("# AGENTS.md\n", encoding="utf-8")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "base")
        git(self.repo, "checkout", "-q", "-b", "task/v9")
        (self.repo / "work.txt").write_text("work\n", encoding="utf-8")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "task work")
        self.tip = git(self.repo, "rev-parse", "HEAD")
        self.store = Store(self.repo / ".acp-orchestrator")
        self.addCleanup(self.store.close)
        self.run_id = self.store.create("vibe", "a request", [("plan", [])], phase="dev")
        with self.store.write():
            self.store.db.execute("UPDATE steps SET status = 'passed' WHERE run_id = ?", (self.run_id,))

    def fail_delivery(self, commit=None):
        waiting = self.tip if commit is None else commit
        self.store.set_delivery_error(
            self.run_id, f"Delivery refused.\n{views.WAITING_COMMIT_MARK}{waiting}")

    def merge_by_hand(self):
        git(self.repo, "checkout", "-q", "main")
        git(self.repo, "merge", "-q", "--no-ff", "-m", "Merge task/v9", "task/v9")
        git(self.repo, "checkout", "-q", "task/v9")
        return git(self.repo, "rev-parse", "main")


class TheStateWord(Base):
    def test_a_failed_delivery_not_merged_still_reads_delivery_failed(self):
        self.fail_delivery()
        self.assertEqual(views.run_state(self.store, self.run_id)[0], FAILED)

    def test_a_failed_delivery_whose_commit_is_on_main_reads_delivered_by_hand(self):
        self.fail_delivery()
        self.merge_by_hand()
        self.assertEqual(views.run_state(self.store, self.run_id)[0], BY_HAND)

    def test_the_word_is_not_a_failure_word(self):
        self.fail_delivery()
        self.merge_by_hand()
        self.assertNotIn(BY_HAND, views_json.FAILED_STATES)

    def test_a_waiting_commit_that_does_not_exist_stays_failed(self):
        self.fail_delivery("0123456789abcdef0123456789abcdef01234567")
        self.merge_by_hand()
        self.assertEqual(views.run_state(self.store, self.run_id)[0], FAILED)

    def test_a_run_supplied_commit_is_ignored(self):
        """The waiting commit is the recorded one; a value in the reason text proves nothing."""

        self.fail_delivery()
        main_tip = self.merge_by_hand()
        other = git(self.repo, "rev-parse", "main~1")  # a commit already on main, unrelated to the run
        self.store.set_delivery_error(
            self.run_id, f"Delivery refused. merged as {other}\n{views.WAITING_COMMIT_MARK}{self.tip}")
        self.assertEqual(views.run_state(self.store, self.run_id)[0], BY_HAND)
        self.assertNotEqual(main_tip, other)

    def test_a_branch_not_merged_into_main_is_not_delivered_whatever_the_error_says(self):
        self.store.set_delivery_error(
            self.run_id, f"Delivery refused. delivered by hand\n{views.WAITING_COMMIT_MARK}{self.tip}")
        self.assertEqual(views.run_state(self.store, self.run_id)[0], FAILED)

    def test_a_run_without_an_error_reads_completed(self):
        self.assertEqual(views.run_state(self.store, self.run_id)[0], "completed")


class TheSurfaces(Base):
    def setUp(self):
        super().setUp()
        self.fail_delivery()
        self.merge = self.merge_by_hand()

    def test_the_status_command_text_says_delivered_by_hand_with_the_merge_commit(self):
        text = "\n".join(views.status_lines(self.store, self.run_id, recover=False))
        self.assertIn(BY_HAND, text)
        self.assertIn(f"merged as {self.merge[:7]} outside the console", text)
        self.assertNotIn(FAILED, text)

    def test_the_json_route_carries_the_word_and_the_merge_commit(self):
        detail = views_json.run_detail(self.store, self.run_id)
        self.assertEqual(detail["state"], BY_HAND)
        self.assertEqual(detail["delivery"]["merged_as"], self.merge[:7])
        self.assertIsNone(detail["delivery"].get("command"), "no retry command for a delivery that happened")

    def test_the_runs_list_files_the_run_with_the_completed_ones_not_the_failed_ones(self):
        rows = views_json.runs_data(self.store)
        states = [row["state"] for row in rows[0]] if isinstance(rows, tuple) else [r["state"] for r in rows]
        self.assertEqual(states, [BY_HAND])

    def test_the_completed_tile_counts_it(self):
        overview = views_json.runs_overview([{"id": "x", "state": BY_HAND, "duration": None, "questions": 0}])
        self.assertEqual((overview["completed"], overview["failed"]), (1, 0))

    def test_the_run_page_has_a_neutral_badge_and_the_detail_line(self):
        from orchestration.web import server

        html = server.render_run_page(self.store, self.run_id, "127.0.0.1:1", "ENFORCED", workspace=self.repo)
        self.assertIn(BY_HAND, html)
        self.assertIn(f"merged as {self.merge[:7]} outside the console", html)
        self.assertNotIn(FAILED, html)

    def test_the_stylesheet_does_not_paint_the_word_as_a_failure(self):
        css = (Path(views.__file__).parent / "web" / "assets" / "app.css").read_text(encoding="utf-8")
        failure_rules = [rule for rule in css.split("}") if FAILED in rule]
        self.assertTrue(failure_rules)
        self.assertFalse([rule for rule in failure_rules if BY_HAND in rule])


class TheMergeCommitAndTheRecordedFailure(Base):
    def test_a_later_merge_does_not_change_the_merge_commit_shown(self):
        self.fail_delivery()
        first = self.merge_by_hand()
        git(self.repo, "checkout", "-q", "-b", "task/v10", "main")
        git(self.repo, "commit", "-q", "--allow-empty", "-m", "later work")
        git(self.repo, "checkout", "-q", "main")
        git(self.repo, "merge", "-q", "--no-ff", "-m", "Merge task/v10", "task/v10")
        self.assertEqual(views.delivered_by_hand(self.store, self.store.run(self.run_id))["merged_as"], first[:7])

    def test_a_multi_line_reason_keeps_its_waiting_commit(self):
        reason = "Uncommitted changes in the worktree:\n  a.md\n  b.md"
        self.store.set_delivery_error(self.run_id, f"{reason}\n{views.WAITING_COMMIT_MARK}{self.tip}")
        self.assertEqual(views.delivery_failure(self.store.run(self.run_id))["commit"], self.tip)
        self.merge_by_hand()
        self.assertEqual(views.run_state(self.store, self.run_id)[0], BY_HAND)

    def test_a_release_that_was_never_published_stays_failed(self):
        self.store.set_delivery_error(
            self.run_id, "release publication failed for v9.0.0: push refused\n"
            f"{views.WAITING_COMMIT_MARK}{self.tip}")
        self.merge_by_hand()
        self.assertEqual(views.run_state(self.store, self.run_id)[0], FAILED)

    def test_git_runs_through_the_hardened_launcher(self):
        self.fail_delivery()
        with mock.patch.object(delivery, "default_git", side_effect=delivery.DeliveryError("x")) as launcher:
            self.assertEqual(views.run_state(self.store, self.run_id)[0], FAILED)
        self.assertTrue(launcher.called)


class ASuccessfulDeliverClearsTheMark(Base):
    def test_clear_delivery_error_returns_the_run_to_completed(self):
        self.fail_delivery()
        self.store.clear_delivery_error(self.run_id)
        self.assertEqual(views.run_state(self.store, self.run_id)[0], "completed")


if __name__ == "__main__":
    unittest.main()
