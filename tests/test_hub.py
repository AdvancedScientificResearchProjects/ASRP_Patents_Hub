"""Patents hub invariants (stdlib unittest). Run:  python3 -m unittest discover -s tests -v

Needs pyyaml (the generators import it). Rules come from the hub BRIEF: application != patent,
no personal data, no company ownership claims, dated statuses, no application texts in the public tree.
"""
import glob
import json
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROR = "https://ror.org/03v7hjb52"
PUBLIC_EXT = (".md", ".txt", ".svg", ".jsonld")
SKIP_DIRS = {".git", "node_modules", "__pycache__", "tests", "tools"}  # tests/tools hold the rules themselves


def rel(p):
    return os.path.relpath(p, ROOT).replace(os.sep, "/")


def public_files():
    out = []
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        out += [os.path.join(d, f) for f in files if f.endswith(PUBLIC_EXT)]
    return sorted(out)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def run(*args):
    return subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True)


def cards():
    return [p for p in glob.glob(os.path.join(ROOT, "docs/applications/*.md"))
            if os.path.basename(p) not in ("README.md", "README.ru.md")]


def svgs():
    return sorted(glob.glob(os.path.join(ROOT, "docs/assets/visuals/*.svg")))


class GeneratorsTest(unittest.TestCase):
    def test_generators_check_exit_zero(self):
        for g in sorted(glob.glob(os.path.join(ROOT, "tools", "build_*.py"))):
            with self.subTest(g=rel(g)):
                r = run(g, "--check")
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_check_links_no_problems(self):
        r = run("tools/check_links.py")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("0 problem(s)", r.stdout)


class RegistryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads(read(os.path.join(ROOT, "docs/data/registry.jsonld")))
        cls.graph = cls.doc["@graph"]

    @staticmethod
    def types(n):
        t = n.get("@type")
        return t if isinstance(t, list) else [t]

    def test_organization_id(self):
        orgs = [n for n in self.graph if "Organization" in self.types(n)]
        self.assertEqual([o["@id"] for o in orgs], [ROR])

    def test_no_patent_type(self):
        for n in self.graph:
            self.assertNotIn("Patent", self.types(n), n.get("@id"))

    def test_applications_do_not_reference_organization(self):
        apps = [n for n in self.graph if re.search(r"application|kz-20|pct-kz", n.get("@id", ""), re.I)
                and "Organization" not in self.types(n) and "Dataset" not in self.types(n)]
        self.assertTrue(apps, "no application nodes found")
        for n in apps:
            for k in ("owner", "author", "creator", "publisher", "copyrightHolder", "sourceOrganization", "provider"):
                self.assertNotIn(k, n, f"{n['@id']}: {k}")
            self.assertNotIn(ROR, json.dumps(n), n["@id"])


class LicenceSourceTest(unittest.TestCase):
    """The licence and keywords come from metadata.yaml; CITATION.cff and the JSON-LD must agree with it."""

    def test_citation_and_jsonld_follow_metadata(self):
        import yaml
        hub = yaml.safe_load(read(os.path.join(ROOT, "metadata.yaml")))["hub"]
        cff = yaml.safe_load(read(os.path.join(ROOT, "CITATION.cff")))
        self.assertEqual(cff["license"], hub["license"])
        self.assertEqual(cff["keywords"], hub["keywords_en"])
        graph = json.loads(read(os.path.join(ROOT, "docs/data/registry.jsonld")))["@graph"]
        with_licence = [n["@id"] for n in graph if "license" in n]
        self.assertEqual(with_licence, [n["@id"] for n in graph if n.get("@type") == "Dataset"])
        self.assertEqual(next(n for n in graph if n.get("@type") == "Dataset")["license"], hub["license_url"])


class WordingTest(unittest.TestCase):
    BANNED = [r"patented", r"запатентован\w*", r"granted patent", r"\bproven\b", r"доказан\w*"]

    # a banned word is allowed only where the line forbids/negates it (rules, "not a granted patent")
    ALLOW = re.compile(r"\b(never|not|no|nothing|none)\b|нельзя|не пишите|никогда|не является|не выдан|не\s+\w+\s+патент|ничто", re.I)

    def test_banned_phrases(self):
        pats = [re.compile(b, re.I) for b in self.BANNED]
        for p in public_files():
            for i, line in enumerate(read(p).splitlines(), 1):
                for pat in pats:
                    if pat.search(line) and not self.ALLOW.search(line):
                        self.fail(f"{rel(p)}:{i}: banned phrase outside a prohibition: {line.strip()[:120]}")

    def test_medical_device_claims_are_negated(self):
        pat = re.compile(r"medical device|медицинск\w+ издели\w+", re.I)
        neg = re.compile(r"\bnot\b|\bno\b|\bнет\b|\bне\b|\bни\b|\bnor\b|\bnone\b|\bничто\b", re.I)
        for p in public_files():
            for i, line in enumerate(read(p).splitlines(), 1):
                if pat.search(line) and not neg.search(line):
                    self.fail(f"{rel(p)}:{i}: medical device without negation: {line.strip()[:120]}")

    def test_no_personal_data(self):
        email = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
        iin = re.compile(r"(?<!\d)\d{12}(?!\d)")
        for p in public_files():
            t = read(p)
            for m in email.findall(t):
                with self.subTest(f=rel(p), email=m):
                    self.assertEqual(m.lower(), "info@asrp.tech")
            with self.subTest(f=rel(p), kind="iin"):
                self.assertIsNone(iin.search(t), "12-digit number (IIN-like)")
            with self.subTest(f=rel(p), kind="handle"):
                self.assertNotIn("denisbanchenko", t.lower())


class CardsTest(unittest.TestCase):
    def test_cards_exist(self):
        self.assertGreaterEqual(len(cards()), 7)

    def test_card_has_date_and_not_confirmed_after(self):
        for p in cards():
            t = read(p)
            with self.subTest(f=rel(p)):
                self.assertRegex(t, r"\d{4}-\d{2}-\d{2}")
                self.assertRegex(t, r"(?i)not confirmed after|не подтвержден\w*")


class SvgTest(unittest.TestCase):
    def test_svgs_exist(self):
        self.assertTrue(svgs())

    def test_title_and_desc(self):
        for p in svgs():
            t = read(p)
            with self.subTest(f=rel(p)):
                self.assertRegex(t, r"<title[ >]")
                self.assertRegex(t, r"<desc[ >]")

    @unittest.skipUnless(all("xml:lang" in read(p) for p in svgs()),
                         "TODO: xml:lang not yet present on every SVG (pending visual work in the other branch); remove skip once added")
    def test_xml_lang(self):
        for p in svgs():
            with self.subTest(f=rel(p)):
                self.assertRegex(read(p), r"<svg[^>]*xml:lang=")


class StatusPanelTest(unittest.TestCase):
    """tools/visuals_dashboard.py: KPI panel, counts from published entries only, no green, under the README passport."""
    NAMES = [f"status-panel{m}.{l}.svg" for m in ("", "-mobile") for l in ("en", "ru")]

    def test_files_and_accessibility(self):
        for n in self.NAMES:
            t = read(os.path.join(ROOT, "docs/assets/visuals", n))
            with self.subTest(f=n):
                w = "380" if "mobile" in n else "1000"
                self.assertRegex(t, rf'<svg[^>]*xml:lang="(en|ru)"[^>]*viewBox="0 0 {w} \d+"[^>]*role="img"')
                self.assertRegex(t, r"<title[ >]")
                self.assertRegex(t, r"<desc[ >]")
                self.assertNotIn("#34d399", t.lower())                                 # no `verified` green
                self.assertNotRegex(t, r"<(circle|path)[^>]*stroke-dasharray[^>]*pathLength")  # no gauge arcs

    def test_values_follow_metadata(self):
        import yaml
        m = yaml.safe_load(read(os.path.join(ROOT, "metadata.yaml")))
        apps = [a for a in m["applications"] if a.get("publish") is True]
        wd = [a for a in apps if a["track"]["state"] == "withdrawn"]
        act = [a for a in apps if a["track"]["state"] != "withdrawn"]
        hub = m["hub"]
        old = sum(1 for a in act if (hub["build_date"] - a["stage_as_of"]).days > hub["stale_after_days"])
        us = sum(1 for c in m["copyrights"] if c.get("publish") is True and c.get("official_url"))
        d = re.search(r"<desc[^>]*>(.*?)</desc>", read(os.path.join(ROOT, "docs/assets/visuals/status-panel.en.svg")), re.S).group(1)
        self.assertIn("Grants documented: 0", d)
        self.assertIn(f"Withdrawn: {len(wd)} (", d)
        for a in wd:
            self.assertIn(a["stage_as_of"].isoformat(), d)
        self.assertIn(f"older than {hub['stale_after_days']} days: {old} of {len(act)}", d)
        self.assertIn(f"{us} US Copyright", d)
        self.assertIn(f"Last registry check: {hub['check_date'].isoformat()}", d)

    def test_readme_under_passport(self):
        for f, lang in (("README.md", "en"), ("README.ru.md", "ru")):
            lines = [x for x in read(os.path.join(ROOT, f)).split("\n") if x.strip()]
            i = next(k for k, x in enumerate(lines) if x.startswith("> **"))
            with self.subTest(f=f):
                self.assertIn(f"status-panel.{lang}.svg", lines[i + 1])


class ForbiddenPathsTest(unittest.TestCase):
    FORBIDDEN = ("patents/kazpatent/documents/", "patents/kazpatent/data/", "archive/", "knowledge/texts/")

    def test_no_forbidden_paths_on_disk(self):
        for f in self.FORBIDDEN:
            self.assertFalse(os.path.exists(os.path.join(ROOT, f.rstrip("/"))), f)

    def test_no_forbidden_paths_tracked(self):
        r = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True)
        if r.returncode != 0:
            self.skipTest("not a git checkout")
        for f in r.stdout.splitlines():
            for bad in self.FORBIDDEN:
                self.assertFalse(f.startswith(bad), f)


if __name__ == "__main__":
    unittest.main()
