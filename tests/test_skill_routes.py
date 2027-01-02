"""Contratos de navegación local, sin modelo ni conexión."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

script = Path(__file__).resolve().parents[1] / "scripts" / "skill_routes.py"
spec = importlib.util.spec_from_file_location("skill_routes", script)
router = importlib.util.module_from_spec(spec)
spec.loader.exec_module(router)


class RouteTests(unittest.TestCase):
    def test_questions_have_local_targets(self):
        for entry in router.SKILLS.glob("*/SKILL.md"):
            with self.subTest(skill=entry.parent.name):
                links = router.routes(entry.parent.name, limit=100)
                self.assertTrue(links)
                for link in links:
                    self.assertTrue(link["title"].endswith("?"), link)
                    self.assertTrue((entry.parent / link["href"]).is_file())

    def test_decisions(self):
        for skill, query, expected in [
            ("technical-task-design", "tipos", "code.md"),
            ("technical-task-design", "prototipo", "visual.md"),
            ("technical-task-design", "Hodei", "boards.md"),
            ("technical-task-design", "existente", "refine-existing.md"),
            ("software-implementation", "donde", "lenses/preventive-review.md"),
            ("delegated-task-loop", "escribir", "global-claims.md"),
            ("nextdraw-authoring", "diagrama", "lenses/diagram.md"),
            ("backlog-agile-workflow", "triage", "lenses/triage.md"),
        ]:
            with self.subTest(skill=skill, query=query):
                result = router.routes(skill, query, limit=1)
                self.assertEqual(result[0]["href"], "references/" + expected)

    def test_do_not_repeat_or_guess(self):
        name = "technical-task-design"
        first = router.routes(name)
        self.assertEqual(len(first), 3)
        seen = [link["href"] for link in first]
        self.assertFalse(any(item["href"] in seen for item in router.routes(name, seen=seen)))
        self.assertEqual(router.routes(name, "xyzxyzxyz"), [])
        with self.assertRaises(ValueError):
            router.routes("../scripts")

    def test_skip_external_missing_and_escaping(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(router, "SKILLS", Path(tmp)):
            root = Path(tmp) / "demo"
            root.mkdir()
            (Path(tmp) / "private.md").touch()
            (root / "alias.md").symlink_to("../private.md")
            (root / "SKILL.md").write_text(
                "[x](../private.md) [y](https://example.org) [z](missing.md) [a](alias.md)")
            self.assertEqual(router.routes("demo"), [])
