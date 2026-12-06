import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import doc_candidate_finder as dcf  # noqa: E402


class TestDocCandidateFinder(unittest.TestCase):
    def test_positive_candidates(self) -> None:
        positives = [
            Path("README.md"),
            Path("docs/guide.md"),
            Path("openapi.yaml"),
            Path("api/swagger.json"),
            Path(".env.example"),
            Path("docker-compose.yml"),
            Path("db/migrations/001_init.sql"),
            Path("adr/0001-dag.md"),
        ]
        for p in positives:
            with self.subTest(path=p):
                self.assertTrue(dcf.is_doc_candidate(p))

    def test_negative_false_positives_rejected(self) -> None:
        negatives = [
            Path("docker/app.json"),
            Path("docker-compose.sh"),
            Path("src/document_service.json"),
            Path("data/product.json"),
            Path("src/service.py"),
            Path("docs/logo.png"),
        ]
        for p in negatives:
            with self.subTest(path=p):
                self.assertFalse(dcf.is_doc_candidate(p))

    def test_find_candidate_docs_skips_ignored_dirs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("# Root\n", encoding="utf-8")
            (root / "docker").mkdir()
            (root / "docker" / "settings.json").write_text("{}", encoding="utf-8")
            (root / "node_modules").mkdir()
            (root / "node_modules" / "README.md").write_text("# Ignored\n", encoding="utf-8")

            found = dcf.find_candidate_docs(root)
            self.assertEqual(found, [Path("README.md")])


if __name__ == "__main__":
    unittest.main()
