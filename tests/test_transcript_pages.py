"""R-OG-87: the step page paginates its transcripts on the server.

Red on v2.9.7: the page rendered every record of the attempt (403 kB for 5000 messages), had no
attempt list, no pager and no message anchors.
"""

import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from orchestration import transcripts  # noqa: E402
from orchestration.state import Store  # noqa: E402
from orchestration.web import server  # noqa: E402
from orchestration.web.reader import ReadOnlyStore  # noqa: E402

#: Bytes of the whole page at the v2.9.7 tree for 5000 messages, measured with the same seed
#: (`/tmp/measure_transcript.py` of the task note): the figure the new page is compared with.
V297_BYTES_5000 = 402998


def message(number):
    return f"message {number:05d}"


class Seed(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="pages-"))
        self.addCleanup(shutil.rmtree, self.root, True)
        store = Store(self.root)
        self.run_id = store.create("vibe", "r", [("plan", [])])
        _step, self.attempt = store.claim(self.run_id)
        store.close()

    def write(self, count, attempt=None, lines=None):
        path = transcripts.transcript_path(self.root, self.run_id, "plan", attempt or self.attempt)
        path.parent.mkdir(parents=True, exist_ok=True)
        rows = lines if lines is not None else [
            json.dumps({"result": message(number)}) for number in range(1, count + 1)]
        path.write_text("\n".join(rows) + "\n", encoding="utf-8")

    def page(self, **query):
        store = ReadOnlyStore(self.root)
        try:
            return server.render_transcript_page(store, self.run_id, "plan", "127.0.0.1:1", "OK", **query)
        finally:
            store.close()

    @staticmethod
    def numbers(body):
        return [int(n) for n in re.findall(r'data-message="(\d+)"', body)]

    @staticmethod
    def texts(body):
        return re.findall(r"message (\d{5})", body)


class PageCutTests(Seed):
    def check(self, count, pages):
        self.write(count)
        seen = []
        for page in range(1, pages + 1):
            body = self.page(page=page)
            numbers = self.numbers(body)
            self.assertEqual(numbers[0], (page - 1) * 50 + 1, (count, page))
            self.assertEqual(numbers[-1], min(count, page * 50), (count, page))
            self.assertEqual(self.texts(body)[0], f"{numbers[0]:05d}")
            self.assertEqual(self.texts(body)[-1], f"{numbers[-1]:05d}")
            self.assertIn(f'data-pages="{pages}"', body)
            self.assertIn(f"{count} messages", body)
            seen += numbers
        self.assertEqual(seen, list(range(1, count + 1)), "a message was lost or repeated")
        beyond = self.page(page=pages + 7)
        self.assertEqual(self.numbers(beyond)[0], (pages - 1) * 50 + 1, "a page past the end is clamped")

    def test_5_messages_are_one_page(self):
        self.check(5, 1)

    def test_50_messages_are_one_page(self):
        self.check(50, 1)

    def test_51_messages_are_two_pages(self):
        self.check(51, 2)

    def test_5000_messages_are_one_hundred_pages(self):
        self.check(5000, 100)

    def test_the_reply_is_cut_by_the_server(self):
        self.write(5000)
        body = self.page()
        size = len(body.encode("utf-8"))
        self.assertLess(size, 20_000)
        self.assertLess(size * 20, V297_BYTES_5000)
        self.assertNotIn("message 00051", body)
        self.assertNotIn("message 05000", body)
        print(f"\nreply for 5000 messages: before {V297_BYTES_5000} bytes, after {size} bytes")

    def test_previous_next_and_page_number(self):
        self.write(120)
        first, middle, last = self.page(page=1), self.page(page=2), self.page(page=3)
        self.assertIn('<span class="disabled" aria-disabled="true">Previous</span>', first)
        self.assertIn('rel="next" href="/runs/', first)
        self.assertIn("Page 2 of 3", middle)
        self.assertIn('rel="prev"', middle)
        self.assertIn('<span class="disabled" aria-disabled="true">Next</span>', last)
        self.assertEqual(self.numbers(last)[-1], 120)

    def test_the_anchor_of_every_message_is_stable_across_pages(self):
        self.write(120)
        self.assertIn('id="m73"', self.page(page=2))
        self.assertNotIn('id="m73"', self.page(page=1))


class ShowAllTests(Seed):
    def test_a_small_attempt_shows_all_without_asking(self):
        self.write(120)
        body = self.page(show_all=True)
        self.assertEqual(self.numbers(body), list(range(1, 121)))
        self.assertNotIn("data-confirm-all", self.page())

    def test_a_large_attempt_asks_first(self):
        self.write(501)
        link = re.search(r'<a class="show-all"[^>]*>', self.page()).group(0)
        self.assertIn('data-confirm-all="501"', link)
        self.assertIn("confirm=1", link)
        refused = self.page(show_all=True)
        self.assertEqual(len(self.numbers(refused)), 50, "an unconfirmed show-all sends one page")
        self.assertIn("confirm before they are all sent", refused)
        confirmed = self.page(show_all=True, confirmed=True)
        self.assertEqual(len(self.numbers(confirmed)), 501)

    def test_the_script_asks_in_the_pages_own_dialog_and_follows_hash_links(self):
        script = (Path(server.__file__).parent / "assets" / "app.js").read_text(encoding="utf-8")
        self.assertIn('scope: "showall"', script)
        self.assertIn("a.show-all[data-confirm-all]", script)
        self.assertIn(r"/^#m(\d+)$/", script)
        self.write(5)
        self.assertIn('<dialog id="confirm"', self.page())


class AttemptTests(Seed):
    def test_the_latest_attempt_is_first_and_the_others_are_listed_one_at_a_time(self):
        store = Store(self.root)
        store.finish(self.run_id, self.attempt, "failed", "boom")
        store.retry(self.run_id, "plan", False)
        _step, second = store.claim(self.run_id)
        store.close()
        self.write(3, attempt=self.attempt, lines=[json.dumps({"result": "OLD-ATTEMPT-LINE"})])
        self.write(3, attempt=second)
        body = self.page()
        self.assertIn(f"attempt {second}", body)
        self.assertIn("message 00003", body)
        self.assertNotIn("OLD-ATTEMPT-LINE", body, "one attempt loads at a time")
        self.assertIn("Other attempts", body)
        self.assertIn(f"?attempt={self.attempt}", body)
        self.assertRegex(body, r"Attempt 1</a> \(id")
        self.assertIn('data-status="failed"', body)
        old = self.page(attempt=self.attempt)
        self.assertIn("OLD-ATTEMPT-LINE", old)
        self.assertNotIn("message 00003", old)
        self.assertIn(f"?attempt={second}", old)

    def test_a_single_attempt_lists_no_others(self):
        self.write(2)
        self.assertNotIn("Other attempts", self.page())


class SafetyTests(Seed):
    def test_a_secret_is_masked_and_a_tag_is_escaped_on_a_page(self):
        self.write(0, lines=[
            json.dumps({"result": "token sk-proj-ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 here"}),
            json.dumps({"result": "<script>alert(1)</script>"}),
        ])
        body = self.page()
        self.assertNotIn("sk-proj-ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", body)
        self.assertNotIn("<script>alert(1)</script>", body)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", body)

    def test_the_phone_layout_rules_exist(self):
        css = (Path(server.__file__).parent / "assets" / "app.css").read_text(encoding="utf-8")
        self.assertIn(".transcript-pager", css)
        self.assertIn("flex-wrap: wrap", css[css.index(".transcript-pager"):])


if __name__ == "__main__":
    unittest.main()
