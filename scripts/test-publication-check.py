"""Regression cases built from harmless synthetic strings; no real credentials."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("publication", Path(__file__).with_name("check-publication.py"))
publication = importlib.util.module_from_spec(spec)
spec.loader.exec_module(publication)


class PublicationTests(unittest.TestCase):
    def test_blocks_sensitive_files(self):
        for path in (".env", "folder/.env.local", "secret.PEM", "id_ed25519", "credentials.json"):
            with self.subTest(path=path):
                self.assertTrue(publication.blocked_path(path))

    def test_allows_documentation_and_example(self):
        for path in ("README.md", ".env.example", "tests/example.json"):
            self.assertFalse(publication.blocked_path(path))

    def test_synthetic_credentials_are_detected(self):
        samples = {
            "GitHub token": "ghp_" + "A" * 36,
            "API key": "sk-" + "proj-" + "A" * 30,
            "AWS access key": "AKIA" + "A" * 16,
            "Google API key": "AIza" + "x" * 35,
            "Private key": "-----BEGIN " + "PRIVATE KEY-----",
            "Credential URL": "https://" + "user:fake" + "@example.invalid",
        }
        for rule, value in samples.items():
            with self.subTest(rule=rule):
                self.assertIn((rule, 2), publication.inspect_text("safe\n" + value))

    def test_placeholders_are_not_credentials(self):
        self.assertEqual(publication.inspect_text("Set API key in environment. Token: ${TOKEN}.\nhttps://example.invalid"), [])

    def test_does_not_return_matched_text(self):
        self.assertEqual(publication.inspect_text("ghp_" + "B" * 36), [("GitHub token", 1)])


if __name__ == "__main__":
    unittest.main(verbosity=2)
