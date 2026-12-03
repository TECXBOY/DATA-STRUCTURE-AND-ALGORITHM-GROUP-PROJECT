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
    html, viewport_count = re.subn(
        r'<meta name="viewport"[^>]*>',
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover, user-scalable=no">',
        html,
    )
    if viewport_count < 1:
        raise SystemExit("Expected pygbag's viewport meta tags were not found.")
    canonical_viewport = (
        '<meta name="viewport" content="width=device-width, initial-scale=1, '
        'viewport-fit=cover, user-scalable=no">'
    )
    html = re.sub(
        r'(<meta name="viewport"[^>]*>)(?:\s*<meta name="viewport"[^>]*>)+',
        canonical_viewport,
        html,
    )
    if "        html, body {" not in html:
        html = re.sub(
            r'<style>',
            '<style>\n'
            '        html, body {\n'
            '            width: 100%;\n'
            '            height: 100%;\n'
            '            margin: 0;\n'
            '            overflow: hidden;\n'
            '            overscroll-behavior: none;\n'
            '            touch-action: none;\n'
            '        }\n',
            html,
            count=1,
        )
    html = html.replace(
        '            background-color: transparent;\n'
        '            width: 100%;',
        '            background-color: transparent;\n'
        '            width: min(100vw, 56.25vh) !important;\n'
        '            height: min(177.777vw, 100vh) !important;\n'
        '            aspect-ratio: 9 / 16;\n'
        '            touch-action: none;',
        1,
    )
    html = html.replace(
        '            position: absolute;\n'
        '            top: 0;\n'
        '            bottom: 0;\n'
        '            left: 0;',
        '            position: absolute !important;\n'
        '            top: 50% !important;\n'
        '            left: 50% !important;\n'
        '            right: auto !important;\n'
        '            bottom: auto !important;\n'
        '            transform: translate(-50%, -50%) !important;',
        1,
    )
    html = html.replace('Ready to start ! Please click/touch page', 'Tap to start')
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
