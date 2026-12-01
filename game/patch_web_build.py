"""Fix the missing BrowserFS URL in pygbag 0.9.3's generated page."""

import re
from pathlib import Path


INDEX_FILE = Path(__file__).parent / "build" / "web" / "index.html"
BROWSERFS_SCRIPT = (
    '<script src="https://cdn.jsdelivr.net/npm/'
    'browserfs@1.4.3/dist/browserfs.min.js"></script>'
)


def main() -> None:
    if not INDEX_FILE.is_file():
        raise SystemExit("Build the game with pygbag before patching its web page.")

    html = INDEX_FILE.read_text(encoding="utf-8")
    html, count = re.subn(
        r'<script\s+src="[^"]*/browserfs\.min\.js"></script>',
        BROWSERFS_SCRIPT,
        html,
        count=1,
    )
    if count != 1:
        raise SystemExit("Expected pygbag's BrowserFS script tag was not found.")

    INDEX_FILE.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
