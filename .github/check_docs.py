"""Check internal Markdown links against tracked paths, including filename case."""
import re
import subprocess
from pathlib import Path
from posixpath import normpath
from urllib.parse import unquote, urlsplit

tracked = set(subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0"))
missing = []
count = 0
for name in ("README.md", 'Projet_MLOPS _Rafik Mohamed Khalil et Ilias Farah et haythame benladoul_5IASDR G4/README.md', "TPS_MLOPS/README.md"):
    doc = Path(name)
    for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8-sig")):
        url = urlsplit(link)
        if url.scheme or not url.path:
            continue
        target = normpath((doc.parent / unquote(url.path)).as_posix())
        count += 1
        if target != "." and target not in tracked and not any(
            p.startswith(target + "/") for p in tracked
        ):
            missing.append(f"{name} -> {link}")
if missing:
    raise SystemExit("\n".join(missing))
print(f"Verified {count} internal links in 3 README files.")
