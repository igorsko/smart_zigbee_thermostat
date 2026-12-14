"""Check repository-local Markdown links without network access."""
from pathlib import Path
import re
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\]\(([^\s)]+)\)")
errors = []
for document in sorted(ROOT.rglob("*.md")):
    if any(part in {".git", "build", "managed_components"} for part in document.relative_to(ROOT).parts):
        continue
    text = document.read_text(encoding="utf-8")
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    for target in LINK.findall(text):
        if target.startswith(("#", "https:", "http:", "mailto:")):
            continue
        path = (document.parent / unquote(target.split("#", 1)[0])).resolve()
        if not path.is_relative_to(ROOT) or not path.exists():
            errors.append(f"{document.relative_to(ROOT)}: {target}")
if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(1)
print("Local Markdown links valid.")
