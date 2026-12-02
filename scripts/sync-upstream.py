#!/usr/bin/env python3
"""Compare our copies with their upstream GitHub repos.

    scripts/sync-upstream.py            report only
    scripts/sync-upstream.py --apply    overwrite changed copies, record the new commit in upstream.json
    scripts/sync-upstream.py ponytail   limit to items whose path ends with that name (combine with --apply)

Content-based: each upstream repo is downloaded once at its default branch and the files under
`subpath` are compared with ours, so it does not depend on version numbers or marketplace pins.
An item may carry `rewrite`: [[regex, replacement], ...], applied to the upstream text files first.
That is how copies merged into the mananas plugin get their paths and names adjusted.
A missing `path` is created, so a new item is added by listing it and running with --apply.
Needs only public GitHub access. Prints a Markdown report (use it as the MR description).
"""
import hashlib
import json
import os
import re
import shutil
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "upstream.json"
SKIP = {".git", ".in_use", "node_modules"}


def get(url: str, accept: str | None = None) -> bytes:
    req = urllib.request.Request(url, headers={"Accept": accept} if accept else {})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


def digest(folder: Path) -> dict:
    """relative path -> hash of the file (or of the link text for a symlink)."""
    out = {}
    for base, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for name in files:
            p = Path(base) / name
            data = os.readlink(p).encode() if p.is_symlink() else p.read_bytes()
            out[str(p.relative_to(folder))] = hashlib.sha256(data).hexdigest()
    return out


def rewrite(folder: Path, rules: list) -> None:
    for p in folder.rglob("*"):
        if p.is_file() and not p.is_symlink():
            try:
                text = p.read_text()
            except UnicodeDecodeError:
                continue
            new = text
            for pattern, replacement in rules:
                new = re.sub(pattern, replacement, new)
            if new != text:
                p.write_text(new)


def download(repo: str, tmp: Path) -> tuple[str, Path]:
    sha = get(f"https://api.github.com/repos/{repo}/commits/HEAD", "application/vnd.github.sha").decode().strip()
    tgz = tmp / f"{repo.replace('/', '_')}.tgz"
    tgz.write_bytes(get(f"https://codeload.github.com/{repo}/tar.gz/{sha}"))
    dest = tmp / repo.replace("/", "_")
    with tarfile.open(tgz) as t:
        t.extractall(dest, filter="data")  # "data" refuses paths and links that escape dest
    tgz.unlink()
    return sha, next(dest.iterdir())  # the single top folder


def main() -> None:
    apply = "--apply" in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    manifest = json.loads(MANIFEST.read_text())
    changed, lines = 0, []
    with tempfile.TemporaryDirectory() as tmp:
        repos: dict[str, tuple[str, Path]] = {}
        for item in manifest["items"]:
            if only and not any(("/" + item["path"]).endswith("/" + a) for a in only):
                continue
            repo = item["repo"]
            try:
                if repo not in repos:
                    repos[repo] = download(repo, Path(tmp))
                sha, top = repos[repo]
            except Exception as e:
                lines.append(f"- ERROR `{item['path']}`: could not fetch {repo}: {e}")
                continue
            up, ours = top / item["subpath"], ROOT / item["path"]
            if not up.is_dir():
                lines.append(f"- ERROR `{item['path']}`: `{item['subpath']}` not found in {repo}")
                continue
            if item.get("rewrite"):
                rewritten = Path(tmp) / f"rewrite_{item['path'].replace('/', '_')}"
                shutil.copytree(up, rewritten, symlinks=True)
                rewrite(rewritten, item["rewrite"])
                up = rewritten
            a, b = digest(ours) if ours.exists() else {}, digest(up)
            added, removed = sorted(b.keys() - a.keys()), sorted(a.keys() - b.keys())
            edited = sorted(k for k in a.keys() & b.keys() if a[k] != b[k])
            if not (added or removed or edited):
                continue
            changed += 1
            shown = [f"+{k}" for k in added[:3]] + [f"-{k}" for k in removed[:3]] + [f"~{k}" for k in edited[:3]]
            lines.append(f"- CHANGED `{item['path']}` ({repo} @ {sha[:10]}, was {item['synced'][:10]}): "
                         f"{len(added)} new, {len(removed)} gone, {len(edited)} edited ({', '.join(shown)})")
            if apply:
                if ours.exists():
                    shutil.rmtree(ours)
                shutil.copytree(up, ours, symlinks=True, ignore=shutil.ignore_patterns(*SKIP))
                item["synced"] = sha
    if apply and changed:
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"# Upstream check: {changed} changed" + (" (applied)" if apply else " (report only)"))
    print("\n".join(lines) or "- nothing changed")


if __name__ == "__main__":
    main()
