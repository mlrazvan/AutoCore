import tempfile
import unittest
from pathlib import Path
from autocore import plan, category

class AutoCoreTests(unittest.TestCase):
    def test_categories(self):
        self.assertEqual(category("photo.JPG"), "Images")
        self.assertEqual(category("unknown"), "Other")

    def test_plan_and_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.txt").write_bytes(b"same")
            (root / "b.txt").write_bytes(b"same")
            (root / "c.csv").write_bytes(b"other")
            (root / "Documents").mkdir()
            (root / "Documents" / "a.txt").write_bytes(b"existing")
            result = plan(root)
            self.assertEqual(len(result["files"]), 3)
            self.assertEqual(result["duplicate_groups"], [["a.txt", "b.txt"]])
            self.assertEqual(result["files"][0]["proposed_path"], str(Path("Documents") / "a_2.txt"))
            self.assertTrue((root / "a.txt").exists())
            self.assertEqual((root / "Documents" / "a.txt").read_bytes(), b"existing")

if __name__ == "__main__":
    unittest.main()
