"""Keep the latest DMG, versioned download and Terminal install in sync."""
from pathlib import Path
import hashlib
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class MacDownloadTests(unittest.TestCase):
    def test_installer_and_links_match_the_published_image(self):
        installer = (ROOT / "install-mac.sh").read_text(encoding="utf-8")
        name = re.search(r"/main/downloads/(Founder-Kit-\d+\.\d+\.\d+\.dmg)'", installer)[1]
        folder = ROOT / "downloads"
        digest = hashlib.sha256((folder / name).read_bytes()).hexdigest()
        self.assertEqual(hashlib.sha256((folder / "Founder-Kit-latest.dmg").read_bytes()).hexdigest(), digest)
        self.assertEqual((folder / (name + ".sha256")).read_text().strip(), f"{digest}  {name}")
        self.assertIn(f"hash='{digest}'", installer)
        for readme in ("README.md", "README.ru.md"):
            text = (ROOT / readme).read_text(encoding="utf-8")
            self.assertIn("downloads/" + name, text)
            self.assertIn("/main/downloads/Founder-Kit-latest.dmg", text)
            self.assertIn("/main/install-mac.sh", text)
