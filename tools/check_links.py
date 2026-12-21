#!/usr/bin/env python3
"""Check every relative link and #anchor of the reader-facing pages; list external URLs; guard against closed links.

Pages: README(.ru).md, AGENTS.md, CLAUDE.md, CONTRIBUTING(.ru).md, CHANGELOG(.ru).md, docs/**/*.md, knowledge/README*.md.
Rules:

  1. A relative link resolves to an existing file or folder inside the repository.
  2. A #anchor exists in the target page: GitHub heading slugs (with -1, -2 for repeats) or <a id="...">.
  3. Every page under docs/ and both READMEs have a language twin (X.md / X.ru.md) and a language switch in their
     first lines.
  4. Closed-link guard (always an error): a link to a private ASRP repository (metadata.yaml ecosystem entries with
     public: false, and the names in tools/closed-repos.local.txt) or to a personal GitHub account's repositories.
     Sole exception: while metadata.yaml source_repos.enabled is true, the exact repository ROOT urls given as
     applications[].source_repo_url or copyrights[].source_repo_url (external repository); any other path in that
     account is an error.
  5. External URLs are listed with --list; --online also requests each one (HEAD, then GET) and reports failures.

    python3 tools/check_links.py [--list] [--online]     # exit 1 on any error
"""
from __future__ import annotations

import argparse
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import unquote

import yaml

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)|!\[[^\]]*\]\(([^)\s]+)\)|(?:src|href|srcset)=\"([^\"]+)\"")
HEAD = re.compile(r"^(#{1,6})\s+(.*?)\s*#*$")
AID = re.compile(r'<a id="([^"]+)"')
FENCE = re.compile(r"^\s*```")
ORG = re.compile(r"^https?://github\.com/AdvancedScientificResearchProjects/([^/#?]+)", re.I)
PERSONAL = re.compile(r"^https?://github\.com/(?!AdvancedScientificResearchProjects/)[^/]+/[^/]+", re.I)
# Names of closed repositories are not kept in this public file: one per line in the untracked
# tools/closed-repos.local.txt (gitignored); ecosystem entries with public: false are added from metadata.yaml.
CLOSED_FILE = ROOT / "tools" / "closed-repos.local.txt"
CLOSED = ({ln.strip().lower() for ln in CLOSED_FILE.read_text(encoding="utf-8").splitlines()
           if ln.strip() and not ln.lstrip().startswith("#")} if CLOSED_FILE.exists() else set())
CLOSED |= {"asrp_patents_hub_sensitive"}   # the closed module mounted at private/ (never linked; never scanned)
TWINLESS = {"AGENTS.md", "CLAUDE.md"}


def gh_slug(h: str) -> str:
    h = re.sub(r"<[^>]+>", "", h)
    h = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", h).replace("`", "").replace("*", "")
    return re.sub(r"[^\w\- ]", "", h.strip().lower()).replace(" ", "-")


_anchors: dict[Path, set[str]] = {}


def anchors(path: Path) -> set[str]:
    if path not in _anchors:
        seen, out, fence = {}, {""}, False
        for line in path.read_text(encoding="utf-8").splitlines():
            if FENCE.match(line):
                fence = not fence
                continue
            if fence:
                continue
            m = HEAD.match(line)
            if m:
                s = gh_slug(m.group(2))
                n = seen.get(s, 0)
                out.add(s if n == 0 else f"{s}-{n}")
                seen[s] = n + 1
            out.update(AID.findall(line))
        _anchors[path] = out
    return _anchors[path]


def online(url: str) -> str | None:
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, method=method, headers={"User-Agent": "asrp-link-check/1.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                if r.status < 400:
                    return None
        except urllib.error.HTTPError as e:
            if method == "GET":
                return f"HTTP {e.code}"
        except Exception as e:  # noqa: BLE001 — network errors are reported, not raised
            if method == "GET":
                return type(e).__name__
    return "unreachable"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--list", action="store_true", help="print every external URL")
    ap.add_argument("--online", action="store_true", help="request every external URL")
    a = ap.parse_args()
    meta = yaml.safe_load((ROOT / "metadata.yaml").read_text(encoding="utf-8"))
    closed = CLOSED | {e["repo"].lower() for e in meta["hub"].get("ecosystem", []) if not e.get("public")}
    allowed = ({x["source_repo_url"] for x in meta["applications"] + (meta.get("copyrights") or [])
                if x.get("publish") is True and x.get("source_repo_url")}
               if (meta.get("source_repos") or {}).get("enabled") is True else set())

    top = ["README.md", "README.ru.md", "AGENTS.md", "CLAUDE.md", "CONTRIBUTING.md", "CONTRIBUTING.ru.md",
           "CHANGELOG.md", "CHANGELOG.ru.md"]
    pages = [ROOT / p for p in top] + sorted((ROOT / "docs").rglob("*.md")) + sorted((ROOT / "knowledge").glob("README*.md"))
    pages = [p for p in pages if p.exists()]
    errors, external, n_links = [], {}, 0
    for page in pages:
        rp = page.relative_to(ROOT).as_posix()
        lines = page.read_text(encoding="utf-8").splitlines()
        if rp not in TWINLESS:
            twin = page.with_name(page.name[:-6] + ".md") if page.name.endswith(".ru.md") else page.with_name(page.name[:-3] + ".ru.md")
            if not twin.exists():
                errors.append(f"{rp}: no language twin {twin.name}")
            if not any("English" in ln and "Русск" in ln for ln in lines[:5]):
                errors.append(f"{rp}: no language switch in the first lines")
        fence = False
        for i, line in enumerate(lines, 1):
            if FENCE.match(line):
                fence = not fence
            if fence or line.lstrip().startswith("<!--"):
                continue
            for m in LINK.finditer(line):
                target = m.group(1) or m.group(2) or m.group(3)
                n_links += 1
                g = ORG.match(target)
                if g and g.group(1).lower().removesuffix(".git") in closed:
                    errors.append(f"{rp}:{i}: link to a closed repository: {target}")
                    continue
                if PERSONAL.match(target) and target not in allowed:
                    errors.append(f"{rp}:{i}: link to a repository outside the organization: {target}")
                    continue
                if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I):
                    if target.startswith(("http://", "https://")):
                        external.setdefault(target, f"{rp}:{i}")
                    continue
                path, _, anchor = target.partition("#")
                dest = (page.parent / unquote(path)).resolve() if path else page
                try:
                    drel = dest.relative_to(ROOT).as_posix()
                except ValueError:
                    errors.append(f"{rp}:{i}: link leaves the repository: {target}")
                    continue
                if not dest.exists():
                    errors.append(f"{rp}:{i}: missing target: {target}")
                elif anchor and dest.suffix == ".md" and anchor not in anchors(dest):
                    errors.append(f"{rp}:{i}: missing anchor #{anchor} in {drel}")
    if a.list or a.online:
        for url, where in sorted(external.items()):
            res = online(url) if a.online else None
            print(f"external: {url}  ({where})" + (f"  FAILED: {res}" if res else ""))
            if res:
                errors.append(f"{where}: external link failed ({res}): {url}")
    for e in errors:
        print(e)
    print(f"checked {len(pages)} pages, {n_links} links ({len(external)} external URLs): {len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
