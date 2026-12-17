import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import build_svgs as b  # noqa: E402


def repo(name, lang="Dart", pushed="2025-01-01T00:00:00Z", desc="", fork=False, archived=False):
    return {"name": name, "description": desc, "language": lang, "pushedAt": pushed,
            "isFork": fork, "isArchived": archived, "url": f"https://github.com/o/{name}"}


PROFILE = {"tiles": [["BLOC", "STATE MGMT"]], "descriptions": {"bad": "Fixed text."}}


class SelectProjects(unittest.TestCase):
    def test_skips_forks_and_archived_and_sorts_newest_first(self):
        repos = [repo("old", pushed="2024-01-01T00:00:00Z"), repo("fork", fork=True),
                 repo("gone", archived=True), repo("new", pushed="2025-06-01T00:00:00Z")]
        self.assertEqual([r["name"] for r in b.select_projects(repos)], ["new", "old"])

    def test_limit_and_name_tiebreak(self):
        repos = [repo(n) for n in "edcbaf"]
        self.assertEqual([r["name"] for r in b.select_projects(repos, limit=3)], ["a", "b", "c"])


class Languages(unittest.TestCase):
    def test_counts_sorted_and_ignores_repos_without_language(self):
        repos = [repo("a"), repo("b"), repo("c", lang="C++"), repo("d", lang=None)]
        self.assertEqual(b.language_counts(repos), [("Dart", 2), ("C++", 1)])

    def test_rest_is_grouped_as_other(self):
        repos = [repo(str(i), lang=l) for i, l in enumerate(["A", "A", "B", "C", "D", "E", "F"])]
        self.assertEqual(b.language_counts(repos, keep=3),
                         [("A", 2), ("B", 1), ("C", 1), ("Other", 3)])


class Description(unittest.TestCase):
    def test_strips_emoji_and_whitespace(self):
        self.assertEqual(b.clean_description("\U0001FA99 Simple  tracker\n\U0001F680 app"), "Simple tracker app")

    def test_empty_gets_placeholder(self):
        self.assertEqual(b.clean_description(""), "No description yet.")

    def test_override_wins(self):
        self.assertEqual(b.clean_description("ugly", override="Nice."), "Nice.")


class View(unittest.TestCase):
    def test_tiles_and_projects(self):
        stats = {"repos": [repo("x", lang="Dart"), repo("y", lang="C++"), repo("bad", lang="Dart"),
                           repo("f", fork=True)]}
        view = b.build_view(stats, PROFILE)
        self.assertEqual(view["tiles"], [("3", "PROJECTS"), ("2", "LANGUAGES"), ("BLOC", "STATE MGMT")])
        bad = next(p for p in view["projects"] if p["name"] == "bad")
        self.assertEqual(bad["desc"], "Fixed text.")
        self.assertEqual(len({p["tint"] for p in view["projects"]}), 3)


class ReadmeBlock(unittest.TestCase):
    def test_replaces_only_between_markers(self):
        s, e = b.START, b.END
        out = b.replace_block(f"top\n{s}\nold\n{e}\nbottom", "new")
        self.assertEqual(out, f"top\n{s}\nnew\n{e}\nbottom")

    def test_missing_markers_raise(self):
        with self.assertRaises(ValueError):
            b.replace_block("no markers", "new")


if __name__ == "__main__":
    unittest.main()
