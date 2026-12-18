import csv
import tempfile
import unittest
import uuid
from datetime import datetime, timezone
from pathlib import Path

from article_push import article_key, fresh, plan, read_published, rename_pairs, send_payload


def article(path, relative, title="New article"):
    return {"path": "content/post/" + path, "permalink": "https://suriyasonphu.com/" + relative,
            "title": title, "kind": "page"}


class PushPlanning(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def publish(self, relative):
        page = self.root / relative / "index.html"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.touch()

    def test_new_translations_only_once(self):
        self.publish("post/test")
        self.publish("en/post/test")
        th, en = article("test/index.th.md", "post/test/", "ภาษาไทย"), article("test/index.en.md", "en/post/test/")
        notices = plan({}, {"test": [en, th]}, self.root)
        self.assertEqual(notices, [{"key": "test", "title": "ภาษาไทย", "url": th["permalink"]}])
        self.assertEqual(plan({"test": [th]}, {"test": [th, en]}, self.root), [])

    def test_edit_move_and_unbuilt_page_are_not_announced(self):
        old = article("old/index.th.md", "post/old/")
        renamed = article("new/index.th.md", "post/new/")
        self.publish("post/new")
        moved = (old["path"], renamed["path"])
        self.assertEqual(plan({"old": [old]}, {"new": [renamed]}, self.root, [moved]), [])
        self.assertEqual(plan({"new": [renamed]}, {"new": [{**renamed, "title": "Edit"}]}, self.root), [])
        self.assertEqual(plan({}, {"future": [article("future/index.th.md", "post/future/")]}, self.root), [])

    def test_csv_path_and_rename_parsing(self):
        path = self.root / "before.csv"
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=["path", "permalink", "title", "kind"])
            writer.writeheader()
            writer.writerow(article("news.th.md", "post/news/", "News, today"))
        self.assertIn("news", read_published(path))
        self.assertEqual(article_key("content/posts/group/abc/index.en.md"), "group/abc")
        diff = self.root / "diff"
        diff.write_bytes(b"A\0content/post/added.md\0R098\0content/post/old.md\0content/post/new.md\0")
        self.assertEqual(list(rename_pairs(diff)), [("content/post/old.md", "content/post/new.md")])

    def test_deduplication_is_stable_and_old_runs_expire(self):
        app = str(uuid.uuid4())
        notice = {"key": "test", "title": "Test", "url": "https://suriyasonphu.com/post/test/"}
        a = send_payload(app, notice)
        b = send_payload(app, {**notice, "title": "Edit"})
        self.assertEqual(a["idempotency_key"], b["idempotency_key"])
        self.assertNotEqual(a["idempotency_key"], send_payload(app, {**notice, "key": "next"})["idempotency_key"])
        self.assertEqual(a["included_segments"], ["Subscribed Users"])
        now = datetime(2026, 12, 18, tzinfo=timezone.utc)
        self.assertTrue(fresh("2026-12-17T00:00:00Z", now))
        self.assertFalse(fresh("2026-11-01T00:00:00Z", now))

    def test_only_canonical_live_output(self):
        self.publish("post/test")
        notice = article("test/index.en.md", "post/test/")
        for wrong in ("http://suriyasonphu.com/post/test/", "https://other.example/post/test/",
                      "https://suriyasonphu.com/%2e%2e/post/test/"):
            self.assertEqual(plan({}, {"test": [{**notice, "permalink": wrong}]}, self.root), [])


if __name__ == "__main__":
    unittest.main()
