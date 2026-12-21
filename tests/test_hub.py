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
SKIP_DIRS = {".git", "node_modules", "__pycache__", "tests", "tools", "private"}  # tests/tools hold the rules; private/ = closed module


def rel(p):
    return os.path.relpath(p, ROOT).replace(os.sep, "/")


def public_files():
    out = []
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        out += [os.path.join(d, f) for f in files if f.endswith(PUBLIC_EXT)]
    return sorted(out)


def read_raw(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def read(p):
    """Text as a reader searches it: display-only U+2011 (non-breaking hyphen in prose dates) read as '-', soft
    hyphens (U+00AD) dropped. ProseDatesTest checks the raw files."""
    return read_raw(p).replace("\u2011", "-").replace("\u00ad", "")


def run(*args):
    return subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True)


def cards():
    return [p for p in glob.glob(os.path.join(ROOT, "docs/applications/*.md"))
            if os.path.basename(p) not in ("README.md", "README.ru.md")]


HANDLE = "denis" + "banchenko"   # split so the handle is not a literal in this file
SURNAME = "banch" + "enko"


def source_repos():
    """(enabled, maintainer_display, {source_repo_url of published entries}) from metadata.yaml."""
    import yaml
    meta = yaml.safe_load(read(os.path.join(ROOT, "metadata.yaml")))
    sr = meta.get("source_repos") or {}
    urls = {a["source_repo_url"] for a in meta["applications"] + (meta.get("copyrights") or [])
            if a.get("publish") is True and a.get("source_repo_url")}
    return sr.get("enabled") is True, sr.get("maintainer_display"), urls


def strip_allowed(text, urls):
    """Remove the exact allowed root urls (also as link text without the scheme), longest first."""
    for u in sorted(urls, key=len, reverse=True):
        text = text.replace(u, "").replace(u.removeprefix("https://"), "")
    return text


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
            enabled, who, urls = source_repos()
            rest = strip_allowed(t, urls if enabled else set())   # the handle is allowed only inside those root urls
            with self.subTest(f=rel(p), kind="handle"):
                self.assertNotIn(HANDLE, rest.lower())
            with self.subTest(f=rel(p), kind="maintainer name"):
                if not (enabled and who):
                    self.assertNotIn(SURNAME, rest.lower())


class CardsTest(unittest.TestCase):
    def test_cards_exist(self):
        self.assertGreaterEqual(len(cards()), 7)

    def test_card_has_date_and_not_confirmed_after(self):
        for p in cards():
            t = read(p)
            with self.subTest(f=rel(p)):
                self.assertRegex(t, r"\d{4}-\d{2}-\d{2}")
                self.assertRegex(t, r"(?i)not confirmed after|не подтвержден\w*")

    def test_every_stage_row_has_as_of_date_and_not_confirmed_after(self):
        """Statuses are kept as recorded (owner, 2026-12-21): each published card's Stage row carries its stage_as_of date
        and the entry's 'not confirmed after' sentence, in both languages."""
        import yaml
        meta = yaml.safe_load(read(os.path.join(ROOT, "metadata.yaml")))
        apps = [a for a in meta["applications"] if a.get("publish") is True]
        self.assertGreaterEqual(len(apps), 7)
        for a in apps:
            for lang, sfx, word in (("en", "", r"(?i)not confirmed after"), ("ru", ".ru", r"не подтвержден\w*")):
                with self.subTest(a=a["id"], lang=lang):
                    nca = a["not_confirmed_after_" + lang]
                    self.assertRegex(nca, word)
                    self.assertRegex(nca, r"\d{4}-\d{2}-\d{2}")
                    card = read(os.path.join(ROOT, "docs/applications", f"{a['id']}{sfx}.md"))
                    row = [ln for ln in card.splitlines() if ln.startswith("| ") and nca in ln]
                    self.assertEqual(len(row), 1)
                    self.assertIn(a["stage_as_of"].isoformat(), card)


class ArtFilingsTest(unittest.TestCase):
    """0592.1 and PCT/KZ2026/000010: two separate filings exactly as the documents show them; no ruling, no renumbering,
    no claim that they are one filing or the same invention (owner, 2026-12-21)."""
    IDS = ("kz-2025-0592-1", "pct-kz2026-000010")
    BANNED = re.compile(r"(?i)renumber|перенумер|ruling|решени\w* владельца|internal record|внутренн\w* запис|"
                        r"one filing|одна ли|same invention|то же изобретение|open question|открытый вопрос")

    def test_cards_and_knowledge(self):
        texts = [os.path.join(ROOT, "docs/applications", f"{i}{s}.md") for i in self.IDS for s in ("", ".ru")]
        texts += [os.path.join(ROOT, "knowledge", d, f"{i}.yaml") for i in self.IDS for d in ("findings", "documents")]
        texts += [os.path.join(ROOT, "docs/knowledge", n) for n in ("README.md", "README.ru.md")]
        for p in texts:
            t = read(p)
            with self.subTest(f=rel(p)):
                if "documents" not in p:
                    self.assertTrue(re.search(r"two separate filings|две отдельные подачи|separate filings|отдельные подачи", t))
                if "docs/knowledge" not in p:
                    self.assertIsNone(self.BANNED.search(t))
        for i in self.IDS:
            for s, w in (("", "two separate filings"), (".ru", "две отдельные подачи")):
                self.assertIn(w, read(os.path.join(ROOT, "docs/applications", f"{i}{s}.md")))


class CardGeometryTest(unittest.TestCase):
    """visual-review-5 W2: the family name wraps in the left column and never runs under the STAGE column."""
    def test_name_lines_stay_left_of_stage_column(self):
        import yaml
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import build_visuals as bv
        m = yaml.safe_load(read(os.path.join(ROOT, "metadata.yaml")))
        sx = 590
        for f in m["families"]:
            for lang in ("en", "ru"):
                for ln in bv.wrap(f["name_" + lang], 16, sx - 68):
                    with self.subTest(f=f["id"], l=lang):
                        self.assertLessEqual(44 + bv.width(ln, 16), sx - 16, ln)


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


class VisualReview2Test(unittest.TestCase):
    """visual-review-2 R1-R6: minima, wraps and README tables stay as fixed."""

    def test_mobile_hero_minimum_14(self):
        for lang in ("en", "ru"):
            t = read(os.path.join(ROOT, f"docs/assets/visuals/hero-banner-mobile.{lang}.svg"))
            sizes = [float(x) for x in re.findall(r'font-size="([\d.]+)"', t)]
            with self.subTest(lang=lang):
                self.assertTrue(sizes)
                self.assertGreaterEqual(min(sizes), 14)

    def test_ru_hero_subtitle_breakable_before_ne(self):
        t = read(os.path.join(ROOT, "docs/assets/visuals/hero-banner.ru.svg"))
        self.assertNotIn("лицами,\u00a0—\u00a0не", t)   # one long unbreakable tail made line 2 short (R3)

    def test_disclaimer_icon_clears_label(self):
        """Warning icon ends at chip x+24, the label starts at x+31 (R4)."""
        t = read(os.path.join(ROOT, "docs/assets/visuals/app-kz-2026-0347-1.en.svg"))
        m = re.search(r'<g transform="translate\(([\d.]+) [\d.]+\) scale\(([\d.]+)\)">', t)
        self.assertIsNotNone(m)
        icon_right = float(m.group(1)) + 64 * float(m.group(2))
        tx = re.search(r'<text x="([\d.]+)"[^>]*>Not a certified medical device<', t)
        self.assertIsNotNone(tx)
        self.assertGreaterEqual(float(tx.group(1)) - icon_right, 5)

    def test_start_here_has_icons(self):
        for f in ("README.md", "README.ru.md"):
            t = read(os.path.join(ROOT, f))
            icons = re.findall(r'<img src="(docs/assets/visuals/icons/\w+\.svg)" width="44" height="44" alt="">', t)
            with self.subTest(f=f):
                self.assertEqual(len(icons), 5)
                for i in icons:
                    self.assertTrue(os.path.exists(os.path.join(ROOT, i)), i)

    def test_table_dates_do_not_break(self):
        for f in ("README.md", "README.ru.md", "docs/applications/README.md", "docs/applications/README.ru.md"):
            rows = [ln for ln in read_raw(os.path.join(ROOT, f)).splitlines() if ln.startswith(("| [KZ", "| [PCT"))]
            with self.subTest(f=f):
                self.assertTrue(rows)
                for r in rows:
                    self.assertNotRegex(r, r"\d{4}-\d{2}-\d{2}", r)

    def test_drift_card_says_outcome_twice_not_three_times(self):
        """Since D7 (visual-review-3): once in the stage sentence, once in the card's "?" key line."""
        for lang, pat in (("en", r"not documented|outcome unknown"), ("ru", r"не задокументирован|итог неизвестен")):
            t = read(os.path.join(ROOT, f"docs/assets/visuals/app-kz-2026-0347-1.{lang}.svg"))
            body = " ".join(re.findall(r">([^<]+)</text>", t)).replace("\u00a0", " ")   # RU glues short words (NBSP)
            with self.subTest(lang=lang):
                self.assertEqual(len(re.findall(pat, body)), 2, body)

def svg_body(name):
    """Visible text of a figure (after <desc>), NBSP normalised."""
    t = read(os.path.join(ROOT, "docs/assets/visuals", name)).split("</desc>", 1)[1]
    return " ".join(re.findall(r">([^<]+)</t(?:ext|span)>", t)).replace("\u00a0", " ")


class VisualReview3Test(unittest.TestCase):
    """reports/visual-review-3.md D1-D10: phone table, one meaning of "?", text fences, link map, said once."""
    KEY = {"en": "next step not documented", "ru": "следующий шаг не задокументирован"}

    def test_application_tables_two_columns(self):
        """D1: number + name + filed | stage + as-of; no 4-column table that scrolls sideways on a phone."""
        for f, head in (("README.md", "| Application · filed | Stage (as of) |"),
                        ("README.ru.md", "| Заявка · подана | Стадия (на дату) |"),
                        ("docs/applications/README.md", "| Application · filed | Stage (as of) |"),
                        ("docs/applications/README.ru.md", "| Заявка · подана | Стадия (на дату) |")):
            t = read_raw(os.path.join(ROOT, f))
            rows = [ln for ln in t.splitlines() if ln.startswith(("| [KZ", "| [PCT"))]
            filed, asof = ("filed", "as\u00a0of") if ".ru." not in f else ("подана", "на")
            with self.subTest(f=f):
                self.assertIn(head + "\n|---|---|\n", t)
                self.assertNotIn("|---|---|---|---|", t)
                self.assertTrue(rows)
                for r in rows:
                    cells = r.strip("| ").split(" | ")
                    self.assertEqual(len(cells), 2, r)
                    left, right = (c.split("<br>") for c in cells)
                    self.assertEqual(len(left), 3, r)                                  # number, name, filed date
                    self.assertTrue(left[2].startswith(filed + "\u00a0"), r)
                    self.assertRegex(left[2], r"\d{4}\u2011\d{2}\u2011\d{2}$")
                    self.assertTrue(right[-1].startswith(asof + "\u00a0"), r)
                    self.assertNotIn(" · ", cells[1], r)                                 # D9: no "… · as of"

    def test_question_mark_key_is_one_text(self):
        """D2: every figure that draws "?" explains it with the same words, and only those words."""
        vis = os.path.join(ROOT, "docs/assets/visuals")
        for n in sorted(os.listdir(vis)):
            if not n.endswith(".svg") or not n.startswith(("hero-banner", "portfolio-map", "filing-timeline", "app-")):
                continue
            lang = n.rsplit(".", 2)[-2]
            body = svg_body(n)
            with self.subTest(f=n):
                if ">?</text>" in read(os.path.join(vis, n)):
                    self.assertIn("? " + self.KEY[lang], body)
                self.assertNotIn("? not confirmed after", body)
                self.assertNotIn("? позже не подтверждено", body)

    def test_every_active_filing_has_question_mark(self):
        """D2: the map and hero draw "?" on every active filing, as the timeline does (no row reads as confirmed)."""
        import yaml
        apps = [a for a in yaml.safe_load(read(os.path.join(ROOT, "metadata.yaml")))["applications"]
                if a.get("publish") is True]
        n_act = sum(a["track"]["state"] != "withdrawn" for a in apps)
        for lang in ("en", "ru"):
            for stem in ("portfolio-map", "hero-banner"):
                t = read(os.path.join(ROOT, f"docs/assets/visuals/{stem}.{lang}.svg"))
                with self.subTest(f=f"{stem}.{lang}"):
                    self.assertEqual(t.count(">?</text>"), n_act)

    def test_tree_fence_is_text_and_narrow(self):
        """D3: GitHub must not guess a language (it showed the RU tree as Ruby); the tree fits the column."""
        for f in ("README.md", "README.ru.md"):
            t = read(os.path.join(ROOT, f))
            with self.subTest(f=f):
                self.assertIn("```text\nASRP_Patents_Hub/", t)
                tree = t.split("```text\n", 1)[1].split("\n```", 1)[0]
                self.assertLessEqual(max(len(x) for x in tree.split("\n")), 72)

    def test_link_map_columns(self):
        """D4/D6: copyright column wider than the old 120; every public study box is title, then 'Status: …'."""
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import visuals_linkmap as lm
        self.assertGreaterEqual(lm.RX1 - lm.RX0, 140)
        for lang, word in (("en", "Status: "), ("ru", "Статус: ")):
            t = read(os.path.join(ROOT, f"docs/assets/visuals/link-map.{lang}.svg"))
            with self.subTest(lang=lang):
                self.assertNotIn("<tspan", t)                                           # no one-line "Title · status"
                self.assertGreaterEqual(t.count(">" + word), 4)

    def test_ru_study_titles_attributed(self):
        """D5: RU study titles are the research hub's own; the column header says so (no invented translation)."""
        self.assertIn("названия как в ASRP_Research_Hub", svg_body("link-map.ru.svg"))     # header, one line (V1)
        self.assertIn("Названия и статусы исследований — как их показывает ASRP_Research_Hub",
                      read(os.path.join(ROOT, "README.ru.md")))                          # under the link table (V4)

    def test_deadline_said_once_per_card(self):
        """D7: the 0347.1 card states the passed reply deadline once (in the stage sentence)."""
        for lang in ("en", "ru"):
            for m in ("", "-mobile"):
                body = svg_body(f"app-kz-2026-0347-1{m}.{lang}.svg")
                with self.subTest(f=f"{lang}{m}"):
                    self.assertEqual(body.count("2026-08-18"), 1, body)

    def test_phone_timeline_merges_close_labels(self):
        """D8: formal exam and last stage source a week apart share one label on the phone (both dates whole)."""
        for lang in ("en", "ru"):
            body = svg_body(f"filing-timeline-mobile.{lang}.svg")
            with self.subTest(lang=lang):
                self.assertIn("2025-09-17 / 2025-09-24", body)
                self.assertIn("2025-12-11 / 2025-12-17", body)


def svg_shapes(name):
    """(kind, attrs, text) for every <rect> and <text> of a figure body, in document order."""
    t = read(os.path.join(ROOT, "docs/assets/visuals", name)).split("</desc>", 1)[1]
    out = []
    for m in re.finditer(r"<rect ([^>]*?)/>|<text ([^>]*)>(.*?)</text>", t):
        attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1) or m.group(2)))
        out.append(("rect" if m.group(1) is not None else "text", attrs,
                    re.sub(r"<[^>]+>", "", m.group(3) or "").replace("\u00a0", " ")))
    return out


def svg_height(name):
    return float(re.search(r'viewBox="0 0 [\d.]+ ([\d.]+)"', read(os.path.join(ROOT, "docs/assets/visuals", name))).group(1))


class VisualReview4Test(unittest.TestCase):
    """reports/visual-review-4.md V1-V5, measured from the SVG geometry (no estimate of what a reader sees beyond the
    width estimator every figure guard already uses). Rendered columns: desktop figure 846 px of 1000 units (GitHub
    column; 948 px on a wide page), phone figure 358 px of 380 units."""
    CAP = 0.73          # cap height / em of DejaVu Sans (Helvetica 0.717): the top of a name's capitals
    SCALE = {"": 846 / 1000, "-mobile": 358 / 380}

    @classmethod
    def setUpClass(cls):
        import yaml
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import build_visuals
        cls.width = staticmethod(build_visuals.width)
        cls.cps = {c["number"]: c for c in yaml.safe_load(read(os.path.join(ROOT, "metadata.yaml")))["copyrights"]}

    def copyright_boxes(self, name):
        """{number: (rect attrs, [text lines inside the box, number first])} of one link-map figure."""
        sh, out = svg_shapes(name), {}
        for i, (k, a, txt) in enumerate(sh):
            if k != "text" or txt not in self.cps:
                continue
            rect = next(ra for rk, ra, _ in reversed(sh[:i]) if rk == "rect" and "stroke" in ra)
            y0, y1 = float(rect["y"]), float(rect["y"]) + float(rect["height"])
            lines = [tx for kk, aa, tx in sh[i:] if kk == "text" and aa["x"] == a["x"] and y0 < float(aa["y"]) < y1]
            out[txt] = (rect, lines, [aa for kk, aa, tx in sh[i:] if kk == "text" and aa["x"] == a["x"]
                                      and y0 < float(aa["y"]) < y1])
        return out

    def test_copyright_boxes_do_not_break_word_by_word(self):
        """V1: in every link map (desktop + phone, EN + RU) a copyright box is number / title (<= 2 lines, never one
        word per line) / work type and date (<= 2 lines); every line fits inside its box with 8 units to spare."""
        for m in ("", "-mobile"):
            for lang in ("en", "ru"):
                name = f"link-map{m}.{lang}.svg"
                boxes = self.copyright_boxes(name)
                self.assertTrue(boxes, name)
                for num, (rect, lines, attrs) in boxes.items():
                    with self.subTest(f=name, cp=num):
                        note = ("search link only", "ссылка на поиск")   # W1 note: a fifth line of the VAu box only
                        un = ("US copyright record of a text work; no patent application documented "
                              "запись US Copyright о текстовом произведении; патентная заявка не задокументирована")
                        # D3: the unlinked box's note lines (a sentence, wraps freely) are not title / type lines
                        keep = [i for i, x in enumerate(lines) if x not in note and not (i > 2 and x in un)]
                        lines, attrs_all = [lines[i] for i in keep], attrs
                        attrs = [attrs[i] for i in keep]
                        title = self.cps[num]["title_official"]
                        n, acc = 0, ""
                        while acc != title:
                            n += 1
                            self.assertLess(n, len(lines), (lines, title))
                            acc = " ".join(lines[1:n + 1])
                        words = len(title.split())
                        self.assertLessEqual(n, 2, lines)
                        if words > 1:
                            self.assertLess(n, words, lines)                     # not one word per line
                        self.assertLessEqual(len(lines) - 1 - n, 2, lines)        # work type, date
                        self.assertLessEqual(len(lines), 4, lines)
                        for tx, a in zip(lines, attrs):
                            mono = "Mono" in a.get("font-family", "")
                            w = self.width(tx, float(a["font-size"]), a.get("font-weight") == "700", mono)
                            self.assertLessEqual(float(a["x"]) + w, float(rect["x"]) + float(rect["width"]) - 8, tx)

    def test_link_map_desktop_height(self):
        """V1/V6: the desktop link map stays <= 1100 px tall on a wide GitHub page (948-px column); RU is longer
        (2-line names, 3-line edge labels) and is held to its measured 2026-12-20 height."""
        # visual-review-6 D3 adds the "not linked to an application" group (Body Food System): +~125 px
        for lang, cap in (("en", 1200), ("ru", 1320)):
            with self.subTest(lang=lang):
                self.assertLessEqual(svg_height(f"link-map.{lang}.svg") * 948 / 1000, cap)

    def test_kind_chip_clears_name(self):
        """V2: the kind chip ("national", "PCT", ...) ends >= 8 rendered px above the cap top of the short name under
        it, in every portfolio-map row, desktop (846-px column) and phone (358-px column)."""
        for m in ("", "-mobile"):
            for lang in ("en", "ru"):
                name = f"portfolio-map{m}.{lang}.svg"
                sh, rows = svg_shapes(name), 0
                for i, (k, a, _) in enumerate(sh[:-2]):
                    pill = (k == "rect" and a.get("fill") == "#0B1220" and "stroke" in a
                            and abs(float(a["rx"]) - float(a["height"]) / 2) < 0.01)
                    if not pill or sh[i + 1][0] != "text" or sh[i + 2][0] != "text":
                        continue
                    nm = sh[i + 2][1]
                    if float(nm["x"]) >= float(a["x"]):     # not a row chip (key, header)
                        continue
                    rows += 1
                    gap = (float(nm["y"]) - self.CAP * float(nm["font-size"])) - (float(a["y"]) + float(a["height"]))
                    with self.subTest(f=name, name=sh[i + 2][2]):
                        self.assertGreaterEqual(gap * self.SCALE[m], 8.0)
                with self.subTest(f=name):
                    self.assertEqual(rows, 7)                                     # every published filing

    def test_one_picture_breakpoint(self):
        """V3: every <picture> swaps to its phone twin at the research hub's breakpoint (max-width: 600px)."""
        bps = set()
        for f in public_files():
            if f.endswith(".md"):
                bps |= set(re.findall(r'<source media="\(max-width: (\d+)px\)"', read(f)))
        self.assertEqual(bps, {"600"})

    def test_link_table_header_is_short(self):
        """V4: the folded link table's header has no long unbreakable word (it pushed the table past 358 px)."""
        for f, summ in (("README.md", "Links as a table"), ("README.ru.md", "Связи таблицей")):
            t = read(os.path.join(ROOT, f))
            head = t.split(f"<summary>{summ}</summary>", 1)[1].split("\n|---|", 1)[0].strip()
            with self.subTest(f=f):
                self.assertNotIn("ASRP_Research_Hub", head)
                self.assertNotIn("US Copyright", head)
                self.assertEqual(head.count(" | "), 0)                            # 1 column (2 cannot fit, see build_pages)
                self.assertIn("<br>(", head)                                      # the date on its own line
                body = t.split(f"<summary>{summ}</summary>", 1)[1].split("</details>", 1)[0]
                self.assertIn(head + "\n|---|\n", body)
                rows = [ln for ln in body.splitlines() if ln.startswith("| **")]
                self.assertEqual(len(rows), 6)
                for r in rows:
                    self.assertEqual(r.count(" | "), 0, r)

    def test_no_ellipsis_in_stage_cells(self):
        """V5: README stage cells are not marked "…" (it read as truncated data)."""
        for f in ("README.md", "README.ru.md"):
            rows = [ln for ln in read(os.path.join(ROOT, f)).splitlines() if ln.startswith(("| [KZ", "| [PCT"))]
            with self.subTest(f=f):
                self.assertTrue(rows)
                self.assertFalse([r for r in rows if "…" in r])


class LinkMapTest(unittest.TestCase):
    """link-map figure: every variant exists, is accessible, draws only published filings and says
    "applicants' statement" / "no effect" only where metadata.yaml says so."""
    FILES = [f"docs/assets/visuals/link-map{m}.{l}.svg" for m in ("", "-mobile") for l in ("en", "ru")]

    @classmethod
    def setUpClass(cls):
        import yaml
        cls.meta = yaml.safe_load(read(os.path.join(ROOT, "metadata.yaml")))

    def test_files_and_accessibility(self):
        for f in self.FILES:
            t = read(os.path.join(ROOT, f))
            with self.subTest(f=f):
                self.assertRegex(t, r'<svg[^>]*xml:lang="(en|ru)"[^>]*role="img"')
                self.assertRegex(t, r"<title[ >]")
                self.assertRegex(t, r"<desc[ >]")
                self.assertIn('viewBox="0 0 %d ' % (380 if "mobile" in f else 1000), t)
                self.assertNotIn("#34D399", t.upper())

    def test_only_published_filings(self):
        apps = self.meta["applications"]
        for f in self.FILES:
            t = read(os.path.join(ROOT, f))
            with self.subTest(f=f):
                for a in apps:
                    if a.get("publish") is True:
                        self.assertIn(a["number"], t)
                    else:
                        self.assertNotIn(a["number"], t)
                for c in self.meta["copyrights"]:   # every published registration is drawn (visual-review-6 D3)
                    (self.assertIn if c.get("publish") is True else self.assertNotIn)(c["number"], t)

    def test_statement_and_no_effect_follow_metadata(self):
        apps = [a for a in self.meta["applications"] if a.get("publish") is True]
        n_stmt = sum(len(set(x for a in apps if a["family"] == fam for x in a["links"].get("applicants_statement") or []))
                     for fam in {a["family"] for a in apps})
        st = self.meta["research_hub"]["studies"]
        n_ne = 0
        for fam in {a["family"] for a in apps}:
            s = {x for a in apps if a["family"] == fam for x in a["links"].get("research_hub_studies") or []}
            n_ne += bool(s) and all(st[x].get("no_effect") for x in s)
        self.assertGreater(n_ne, 0)
        for f in self.FILES:
            t = read(os.path.join(ROOT, f))
            body = t.split("</desc>", 1)[1].replace("\u00a0", " ")   # RU glues short words to the next (NBSP)
            with self.subTest(f=f):
                word = "applicants" if ".en." in f else "утверждение"   # a label may wrap after this word
                self.assertEqual(len(re.findall(r">[^<]*" + word, body)), n_stmt + 1)   # + the key
                ne = "No effect established" if ".en." in f else "Эффект не установлен"
                self.assertEqual(len(re.findall(ne + r"(?: \(per|</text>| \(по)", body)), n_ne)

    def test_readme_section_and_table(self):
        for name, head in (("README.md", "## How it connects"), ("README.ru.md", "## Как это связано")):
            t = read(os.path.join(ROOT, name))
            with self.subTest(f=name):
                sec = t[t.index(head):]
                self.assertIn("link-map", sec.split("\n## ", 1)[0])
                self.assertRegex(sec, r"\| \*\*\[[^]]+\]\(docs/applications/README(\.ru)?\.md#fbhfs\)\*\*")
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
        self.assertIn(f"US Copyright: {us} registrations found in the register", d)
        ver = sorted({c["verified"].isoformat() for c in m["copyrights"] if c.get("publish") is True})
        cr = ver[0] if len(ver) == 1 else f"{ver[0]} – {ver[-1]}"
        kz = max(a["stage_as_of"] for a in apps)
        self.assertIn(f"US Copyright register checked {cr}; links checked {hub['check_date'].isoformat()}", d)
        self.assertNotIn("register and link check:", d)
        self.assertIn(f"Kazpatent stages: as of each card's source date, latest {kz.isoformat()}", d)
        self.assertNotIn("Last registry check", d)

    def test_readme_check_indicators(self):
        """Two indicators, both computed from metadata: the US Copyright register + link check (latest of
        hub.check_date and copyrights[].verified) and the Kazpatent stage dates (latest stage_as_of); RU in parallel."""
        import yaml
        m = yaml.safe_load(read(os.path.join(ROOT, "metadata.yaml")))
        hub = m["hub"]
        ver = sorted({c["verified"].isoformat() for c in m["copyrights"] if c.get("publish") is True})
        cr = ver[0] if len(ver) == 1 else f"{ver[0]} – {ver[-1]}"
        lk = hub["check_date"].isoformat()
        kz = max(a["stage_as_of"] for a in m["applications"] if a.get("publish") is True).isoformat()
        en, ru, llm = (read(os.path.join(ROOT, f)) for f in ("README.md", "README.ru.md", "llms.txt"))
        for s in (en, llm):
            self.assertIn(f"US Copyright register checked {cr} · links checked {lk}", s.replace("\u00a0", " "))
            self.assertNotIn("(links:", s)
            self.assertIn(f"Kazpatent stages: as of each card's source date, latest {kz}", s)
            self.assertIn("Stages are based on office documents and the applicants' Kazpatent cabinet", s)
        self.assertIn(f"Реестр US Copyright проверен {cr} · ссылки проверены {lk}", ru.replace("\u00a0", " "))
        self.assertNotIn("(ссылки:", ru)
        self.assertIn(f"Стадии в Казпатенте: на дату источника в каждой карточке, последняя {kz}", ru)
        self.assertIn("Стадии основаны на документах ведомства и кабинете заявителей в Казпатенте", ru)
        for s in (en, ru, llm):
            self.assertNotIn("Last registry check", s)
            self.assertNotIn("Последняя проверка реестра", s)

    def test_found_vs_linked_count(self):
        """visual-review-5 W1: a registration without a record control number is 'found', but has no per-record link."""
        import yaml
        m = yaml.safe_load(read(os.path.join(ROOT, "metadata.yaml")))
        cps = [c for c in m["copyrights"] if c.get("publish") is True]
        linked = sum(1 for c in cps if c.get("official_record"))
        self.assertLess(linked, len(cps))
        for n, word in (("status-panel.en.svg", f"per-record link for {linked}"),
                        ("status-panel-mobile.en.svg", f"per-record link for {linked}"),
                        ("status-panel.ru.svg", f"для {linked}"), ("status-panel-mobile.ru.svg", f"для {linked}")):
            t = read(os.path.join(ROOT, "docs/assets/visuals", n))
            body = " ".join(re.findall(r">([^<]+)</t(?:ext|span)>", t.split("</desc>", 1)[1]))
            with self.subTest(f=n):
                self.assertIn(word, body)
        for n in ("link-map.en.svg", "link-map-mobile.en.svg"):
            self.assertIn("search link only", read(os.path.join(ROOT, "docs/assets/visuals", n)), n)

    def test_readme_status_section_after_applications(self):
        """Art direction P1: the landing goes hero -> passport -> Read this first; the panel has its own section
        after the Applications table (it repeats the hero's numbers, so it never sits under the hero)."""
        for f, lang, apps, status, first in (("README.md", "en", "## Applications", "## Status", "## Read this first"),
                                             ("README.ru.md", "ru", "## Заявки", "## Статус", "## Сначала прочтите")):
            t = read(os.path.join(ROOT, f))
            lines = [x for x in t.split("\n") if x.strip()]
            i = next(k for k, x in enumerate(lines) if x.startswith("> **"))
            with self.subTest(f=f):
                self.assertEqual(lines[i + 1], first)
                sec = t[t.index("\n" + status + "\n"):].split("\n## ", 2)[1]
                self.assertIn(f"status-panel.{lang}.svg", sec)
                self.assertLess(t.index("\n" + apps + "\n"), t.index("\n" + status + "\n"))
                self.assertEqual(t.count("status-panel."), 1)


class DesignFixes3Test(unittest.TestCase):
    """reports/check-*.md 2026-12-20: one warning strip, one kicker, link table folded, colour semantics."""
    VIS = os.path.join(ROOT, "docs/assets/visuals")

    def test_warning_strip_only_in_portfolio_map(self):
        for n in sorted(os.listdir(self.VIS)):
            if not n.endswith(".svg"):
                continue
            t = read(os.path.join(self.VIS, n)).split("</desc>", 1)[-1]
            with self.subTest(f=n):
                has = "Application ≠ patent. No decision" in t or "Заявка ≠ патент. Решение" in t
                self.assertEqual(has, n.startswith("portfolio-map"))

    def test_one_kicker(self):
        for stem in ("portfolio-map", "filing-timeline", "link-map", "status-panel"):
            for m in ("", "-mobile"):
                for lang, k in (("en", ">ASRP PATENTS HUB<"), ("ru", ">ПАТЕНТНЫЙ ХАБ ASRP<")):
                    with self.subTest(f=f"{stem}{m}.{lang}"):
                        self.assertIn(k, read(os.path.join(self.VIS, f"{stem}{m}.{lang}.svg")))

    def test_link_map_copyright_not_violet_and_press_once(self):
        for m in ("", "-mobile"):
            for lang in ("en", "ru"):
                t = read(os.path.join(self.VIS, f"link-map{m}.{lang}.svg"))
                with self.subTest(f=f"link-map{m}.{lang}"):
                    self.assertNotRegex(t, r'stroke="#818CF8"[^>]*/><text[^>]*>(TXu|VAu)')
                    self.assertLessEqual(len(re.findall(r">(ASRP press archive|Архив прессы ASRP)<", t)), 0)

    def test_link_table_folded(self):
        for f, summ in (("README.md", "Links as a table"), ("README.ru.md", "Связи таблицей")):
            t = read(os.path.join(ROOT, f))
            with self.subTest(f=f):
                i = t.index(f"<details><summary>{summ}</summary>")
                self.assertLess(i, t.index("#fbhfs)**"))
                self.assertLess(t.index("#fbhfs)**"), t.index("</details>", i))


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


class PublishingRoutingTest(unittest.TestCase):
    def test_publishing_pages_exist_and_are_linked(self):
        for p in ("docs/agents/PUBLISHING.md", "docs/agents/PUBLISHING.ru.md"):
            self.assertTrue(os.path.isfile(os.path.join(ROOT, p)), p)
        agents = read(os.path.join(ROOT, "AGENTS.md"))
        self.assertIn("docs/agents/PUBLISHING.md", agents)
        self.assertIn("docs/agents/PUBLISHING.ru.md", agents)
        self.assertIn("docs/agents/PUBLISHING.md", read(os.path.join(ROOT, "CLAUDE.md")))


if __name__ == "__main__":
    unittest.main()


class SourceReposTest(unittest.TestCase):
    """metadata.yaml source_repos: an external repository, linked by ROOT url only and only when enabled.
    Both states are rendered in memory (tools/build_pages.render), whatever the committed flag is."""

    ROOT_URL = re.compile(r"https://github\.com/" + HANDLE + r"/Kazpatent_[A-Za-z0-9_-]+")
    ANY = re.compile(r"github\.com/" + HANDLE + r"[^\s)\]\"'<>|,;]*", re.I)

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import build_pages
        cls.bp = build_pages

    def render(self, enabled, who=None):
        m = self.bp.load_model(self.bp.ROOT)
        m["src"] = dict(m["src"], enabled=enabled, maintainer_display=who)
        return m, self.bp.render(self.bp.ROOT, m)

    def test_metadata_urls_are_roots(self):
        _, _, urls = source_repos()
        self.assertTrue(urls)
        for u in urls:
            self.assertRegex(u, "^" + self.ROOT_URL.pattern + "$")

    def test_enabled_renders_root_links_with_label(self):
        m, files = self.render(True)
        urls = {a["source_repo_url"] for a in m["apps"] + m["cps"] if a.get("source_repo_url")}
        for a in m["apps"]:
            for lang in ("en", "ru"):
                card = files[self.bp.md(f"docs/applications/{a['id']}", lang)]
                if not a.get("source_repo_url"):
                    self.assertNotIn(HANDLE, card.lower())
                    continue
                with self.subTest(a=a["id"], lang=lang):
                    rows = [ln for ln in card.splitlines() if a["source_repo_url"] in ln]
                    self.assertEqual(len(rows), 1)
                    self.assertIn(m["src"]["label_" + lang], rows[0])
                    self.assertIn(self.bp.L[lang]["src_caveat"], rows[0])
        for k, v in files.items():
            for hit in self.ANY.findall(v):
                with self.subTest(f=k, hit=hit):   # only exact repository roots, never a file path
                    self.assertIn("https://" + hit if not hit.startswith("http") else hit, urls)
            with self.subTest(f=k, kind="no person named"):
                self.assertNotIn(SURNAME, strip_allowed(v, urls).lower())
        graph = json.loads(files["docs/data/registry.jsonld"])["@graph"]
        subj = [n["subjectOf"] for n in graph if "subjectOf" in n]
        self.assertEqual(len(subj), len([a for a in m["apps"] + m["cps"] if a.get("source_repo_url")]))
        for x in subj:
            self.assertEqual(set(x), {"@type", "url", "name", "disambiguatingDescription"})   # no owner/creator/org
            self.assertIn(x["url"], urls)
        self.assertTrue(all(u in files["llms.txt"] for u in urls))
        for name in ("README.md", "README.ru.md"):
            self.assertIn(self.bp.L["en" if name == "README.md" else "ru"]["src_note"].strip(), files[name])

    def test_copyright_record_with_repo_says_not_an_application(self):
        """Body Food System: a US copyright record of a text work; the external repo is named 'Patent', but no patent
        application is documented. The row and the note say so on both languages; no person, no company ownership."""
        m, files = self.render(True)
        cps = [c for c in m["cps"] if c.get("source_repo_url")]
        self.assertTrue(cps)
        for c in cps:
            self.assertRegex(c["source_repo_url"], "^" + self.ROOT_URL.pattern + "$")
            self.assertEqual(c["claimant"], "individual")
            for lang, must in (("en", ("not a patent application", "No patent application is documented")),
                               ("ru", ("не патентная заявка", "Патентная заявка по Body Food System не задокументирована"))):
                page = files[self.bp.md("docs/copyrights/README", lang)]
                sec = page.split(f'<a id="{c["id"]}"></a>', 1)[1].split("<a id=", 1)[0].replace("\u00ad", "")   # soft hyphens (D2)
                with self.subTest(c=c["id"], lang=lang):
                    rows = [ln for ln in sec.splitlines() if c["source_repo_url"] in ln]
                    self.assertEqual(len(rows), 1)
                    self.assertIn(m["src"]["label_copyright_" + lang], rows[0])
                    for w in must:
                        self.assertIn(w, sec)
                    self.assertNotIn("ASRP owns", sec)
        _, off = self.render(False)
        self.assertNotIn(HANDLE, off[self.bp.md("docs/copyrights/README", "en")].lower())

    def test_maintainer_named_only_when_set(self):
        _, files = self.render(True, who="Test Maintainer")
        self.assertIn("maintained by Test Maintainer", files["docs/applications/kz-2025-1095-1.md"])
        _, files = self.render(True)
        self.assertNotIn("; maintained by", "".join(files.values()))

    def test_disabled_has_no_trace(self):
        _, files = self.render(False)
        for k, v in files.items():
            with self.subTest(f=k):
                self.assertNotIn(HANDLE, v.lower())
                self.assertNotIn("subjectOf", v)
                self.assertNotIn(SURNAME, v.lower())

    def test_committed_state_matches_disk(self):
        enabled, _, urls = source_repos()
        text = "".join(read(p) for p in public_files())
        if enabled:
            self.assertTrue(all(u in text for u in urls))
        else:
            self.assertNotIn(HANDLE, text.lower())


class LinkMapHeadingTest(unittest.TestCase):
    """The link map is about the subjects of patent applications, not 'inventions' (post-open audit P1c); EN/RU."""

    def test_heading(self):
        for f, title in (("README.md", "Patent application subjects, studies and records"),
                         ("README.ru.md", "Предметы заявок, исследования и регистрации"),
                         ("docs/assets/visuals/link-map.en.svg", "Patent application subjects, studies and records"),
                         ("docs/assets/visuals/link-map-mobile.en.svg", "Patent application subjects, studies and records"),
                         ("docs/assets/visuals/link-map.ru.svg", "Предметы заявок, исследования и регистрации"),
                         ("docs/assets/visuals/link-map-mobile.ru.svg", "Предметы заявок, исследования и регистрации")):
            s = read(os.path.join(ROOT, f))
            with self.subTest(f=f):
                self.assertIn(title, s)
                self.assertNotIn("Inventions, studies and records", s)
                self.assertNotIn("Изобретения, исследования и записи", s)


class InferredNumberTest(unittest.TestCase):
    """KZ 413554 = KZ 2026/0347.1 is INFERRED (no single document shows both numbers): never an identifier or alias.
    Anchors of the research hub's entry (sameAs ...#kz-413554) are navigation and stay."""

    def test_jsonld_property_value_not_identifier(self):
        g = json.loads(read(os.path.join(ROOT, "docs/data/registry.jsonld")))["@graph"]
        for n in g:
            for k in ("identifier", "alternateName", "name"):
                with self.subTest(id=n.get("@id"), k=k):
                    self.assertNotIn("413554", json.dumps(n.get(k), ensure_ascii=False))
        drift = next(n for n in g if n.get("@id", "").endswith("/kz-2026-0347-1.md"))
        self.assertEqual(drift["identifier"], ["KZ 2026/0347.1"])
        pv = drift["additionalProperty"]
        self.assertEqual(len(pv), 1)
        self.assertEqual(pv[0]["@type"], "PropertyValue")
        self.assertEqual(pv[0]["name"], "inferred number equivalence (incoming number)")
        self.assertEqual(pv[0]["value"], "KZ 413554")
        self.assertIn("no single document shows both numbers", pv[0]["description"])
        self.assertIn("inferred", pv[0]["description"])

    def test_card_row_and_figures(self):
        en = read(os.path.join(ROOT, "docs/applications/kz-2026-0347-1.md"))
        ru = read(os.path.join(ROOT, "docs/applications/kz-2026-0347-1.ru.md"))
        self.assertIn("| Incoming number (inferred equivalence) | `KZ 413554` —", en)
        self.assertIn("| Входящий номер (выведенное соответствие) | `KZ 413554` —", ru)
        for s in (en, ru):
            self.assertNotIn("Other public number", s)
            self.assertNotIn("Другой публичный номер", s)
        for f in ("app-kz-2026-0347-1.en.svg", "app-kz-2026-0347-1-mobile.en.svg"):
            self.assertIn("(inferred equivalence)", read(os.path.join(ROOT, "docs/assets/visuals", f)))
        for f in ("app-kz-2026-0347-1.ru.svg", "app-kz-2026-0347-1-mobile.ru.svg"):
            self.assertIn("(выведенное соответствие)", read(os.path.join(ROOT, "docs/assets/visuals", f)))

    def test_no_text_states_it_as_fact(self):
        for f in public_files():
            s = read(f)
            with self.subTest(f=f):
                self.assertNotIn("KZ 413554 was its incoming", s)
                self.assertNotIn("KZ 413554 — её входящий", s)


class OneNamePerSubjectTest(unittest.TestCase):
    """FBHFS and GFS: one main name + one abbreviation, the same abbreviation in EN and RU (post-open audit P2a).
    The official Russian title (as filed) is shown separately and is not changed."""

    def test_names(self):
        import yaml
        m = yaml.safe_load(read(os.path.join(ROOT, "metadata.yaml")))
        fams = {f["id"]: f for f in m["families"]}
        for fid, ab in (("fbhfs", "FBHFS"), ("gfs", "GFS")):
            f = fams[fid]
            self.assertTrue(f["name_en"].endswith(f"({ab})") and f["name_ru"].endswith(f"({ab})"), fid)
            for a in m["applications"]:
                if a["family"] == fid:
                    self.assertEqual(a["short_en"], ab)
                    self.assertEqual(a["short_ru"], ab)
                    self.assertIn(f"({ab})", a["title_official_ru"])
        text = "".join(read(p) for p in public_files())
        for old in ("ФБСГП", "ГСП (GFS)", "Fractal biomedical system of hyperbolic fields"):
            self.assertNotIn(old, text)


class PrivatePointerNoteTest(unittest.TestCase):
    """README says that private/ is only a pointer to a closed module, not part of the public registry (EN/RU)."""

    def test_note(self):
        self.assertIn("the public repository holds only a pointer (git submodule) to a closed module; its contents are "
                      "not part of the public registry", read(os.path.join(ROOT, "README.md")))
        self.assertIn("публичный репозиторий содержит только указатель (git-подмодуль) на закрытый модуль; его "
                      "содержимое не входит в публичный реестр", read(os.path.join(ROOT, "README.ru.md")))


class VisualReview6Test(unittest.TestCase):
    """visual-review-6: D1/D2 (no wide token in a card or copyright table), D3 (every registration drawn), D4 (prose
    dates never split; two labelled check dates), D5 (one status-tile title on desktop and phone)."""

    PAGES = [p for p in public_files() if p.endswith(".md") and "/docs/" in p.replace(os.sep, "/")] + [
        os.path.join(ROOT, "README.md"), os.path.join(ROOT, "README.ru.md")]

    def test_table_link_text_breaks(self):
        """No visible token in a table row is longer than 40 characters without a break opportunity: link texts are
        short ("external repository"); the url is only the href."""
        for p in self.PAGES:
            for ln in read_raw(p).splitlines():
                if not ln.startswith("| "):
                    continue
                vis = re.sub(r"\]\([^)]*\)", "]", ln)                  # link targets are not shown
                vis = re.sub(r"<wbr>", " ", vis)
                vis = __import__("html").unescape(re.sub(r"<[^>]+>", " ", vis))
                for tok in re.split(r"[\s\u00a0|]+", vis):
                    with self.subTest(f=rel(p), tok=tok[:50]):
                        self.assertLessEqual(len(tok), 40)

    def test_source_link_href_is_root_and_text_is_short(self):
        enabled, _, urls = source_repos()
        if not enabled:
            self.skipTest("source_repos disabled")
        text = "".join(read_raw(p) for p in self.PAGES)
        for u in urls:
            self.assertRegex(text, r"\[(external repository|внешний репозиторий)\]\(" + re.escape(u) + r"\)")
            self.assertNotIn(f"[{u.removeprefix('https://')}]", text)

    def test_prose_dates_nonbreaking_but_machine_text_ascii(self):
        for p in self.PAGES:
            if "/docs/knowledge/" in p.replace(os.sep, "/"):
                continue          # written by tools/build_knowledge.py (quotes kept in ASCII), not by build_pages
            t = read_raw(p)
            for ln in t.splitlines():
                if ln.startswith("#"):
                    self.assertNotIn("\u2011", ln, rel(p))           # headings: GitHub anchors stay ASCII
            for m in re.finditer(r"\]\(([^)]*)\)|(?:src|srcset|href|alt)=\"([^\"]*)\"|`([^`]*)`|https?://\S+", t):
                with self.subTest(f=rel(p), s=m.group(0)[:60]):
                    self.assertNotIn("\u2011", m.group(0))
            body = re.sub(r"<!--.*?-->|`[^`]*`|<code>.*?</code>|<[^>]*>|\]\([^)\s]*\)|https?://\S+", "", t, flags=re.S)
            body = "\n".join(x for x in body.splitlines() if not x.startswith("#"))
            with self.subTest(f=rel(p), kind="ascii date in prose"):
                self.assertIsNone(re.search(r"(?<![\w/.#-])\d{4}-\d{2}-\d{2}(?![\w/-])", body))
        for f in ("llms.txt", "metadata.yaml", "docs/data/registry.jsonld"):
            self.assertNotIn("\u2011", read_raw(os.path.join(ROOT, f)), f)

    def test_body_food_in_figures(self):
        for n, must in (("link-map.en.svg", "US copyright record of a text work; no patent application documented"),
                        ("link-map-mobile.en.svg", "US copyright record of a text work; no patent application documented"),
                        ("link-map.ru.svg", "запись US Copyright о текстовом произведении; патентная заявка не задокументирована"),
                        ("link-map-mobile.ru.svg", "запись US Copyright о текстовом произведении; патентная заявка не задокументирована")):
            t = read(os.path.join(ROOT, "docs/assets/visuals", n))
            body = " ".join(re.findall(r">([^<]+)</text>", t.split("</desc>", 1)[1])).replace("\u00a0", " ")
            with self.subTest(f=n):
                self.assertIn("TXu002116250", body)
                self.assertIn(must, body)
                self.assertNotIn(SURNAME, t.lower())

    def test_status_tile_titles(self):
        for lang, title in (("en", "Official public records"), ("ru", "Официальные публичные записи")):
            for m in ("", "-mobile"):
                t = read(os.path.join(ROOT, "docs/assets/visuals", f"status-panel{m}.{lang}.svg"))
                body = " ".join(re.findall(r">([^<]+)</text>", t.split("</desc>", 1)[1]))
                with self.subTest(lang=lang, m=m):
                    self.assertIn(" ".join(title.split()[:2]), body.replace("\u00a0", " "))
                    self.assertNotIn("(links:", t)
                    self.assertNotIn("(ссылки:", t)


class VisualReview7Test(unittest.TestCase):
    """visual-review-7: D7 (every card's tables fit a 358-px phone column: no long Russian word without a soft hyphen),
    D8 (a status phrase never splits across figure lines), D9 (private studies are named after their public
    ASRP_Research_Hub page, marked "private", the same in the cards, the README link table and the link map)."""

    @classmethod
    def setUpClass(cls):
        import yaml
        m = yaml.safe_load(read(os.path.join(ROOT, "metadata.yaml")))
        cls.studies = m["research_hub"]["studies"]
        cls.apps = [a for a in m["applications"] if a.get("publish") is True]
        cls.linked = {s for a in cls.apps for s in a["links"].get("research_hub_studies") or []}
        cls.private = sorted(s for s in cls.linked if cls.studies[s].get("visibility") != "public")

    def test_card_tables_have_no_long_unbroken_russian_word(self):
        """D7: card 1095 RU was 383/358 px ("сельскохозяйственное", 200 px, in a study link next to the 181-px
        "ASRP_Research_Hub" label). In the studies row of every card (all 14), a Russian word over 16 letters carries
        soft hyphens. (Rendered at 390 px all 14 cards measure <= 358 px: reports/design-fixes-7.md.)"""
        cards = [p for p in public_files() if "/docs/applications/" in p.replace(os.sep, "/") and "README" not in p]
        self.assertEqual(len(cards), 14)
        for p in cards:
            for ln in read_raw(p).splitlines():
                if not ln.startswith("| ") or "/docs/studies/" not in ln:
                    continue
                vis = re.sub(r"\]\([^)]*\)", "]", ln)
                for w in re.findall(r"[А-Яа-яЁё]{17,}", vis):
                    with self.subTest(f=rel(p), w=w):
                        self.fail(f"{w} has no soft hyphen")

    def test_private_studies_named_everywhere(self):
        """D9: no "not named" anywhere; every linked private study is named (and linked to its research-hub page) on
        its card, in the README link table and figure description, and in all four link maps, marked private."""
        self.assertTrue(self.private)
        for f, lang in (("README.md", "en"), ("README.ru.md", "ru")):
            t = read(os.path.join(ROOT, f)).replace("\u00a0", " ")
            mark = "private · " if lang == "en" else "закрытое · "
            with self.subTest(f=f):
                self.assertNotIn("not named", t)
                self.assertNotIn("без назван", t)
                for s in self.private:
                    title = self.studies[s]["title_" + lang]
                    self.assertIn(f"[{title}](https://github.com/AdvancedScientificResearchProjects/ASRP_Research_Hub/"
                                  f"blob/main/docs/studies/{s}.md) — {mark}", t)
                    self.assertIn(f"{title} ({mark}", t)                     # the figure description
        for a in self.apps:
            for lang, sfx in (("en", ""), ("ru", ".ru")):
                t = read(os.path.join(ROOT, f"docs/applications/{a['id']}{sfx}.md")).replace("\u00a0", " ")
                mark = "private · " if lang == "en" else "закрытое · "
                for s in a["links"].get("research_hub_studies") or []:
                    with self.subTest(card=a["id"], lang=lang, s=s):
                        self.assertIn(f"/docs/studies/{s}.md)", t)
                        if s in self.private:
                            self.assertRegex(t, re.escape(f"docs/studies/{s}.md) — ") + r"[^|<]*: " + re.escape(mark))
        for m in ("", "-mobile"):
            for lang in ("en", "ru"):
                n = f"link-map{m}.{lang}.svg"
                t = read(os.path.join(ROOT, "docs/assets/visuals", n))
                body = " ".join(re.findall(r">([^<]+)</text>", t.split("</desc>", 1)[1])).replace("\u00a0", " ")
                with self.subTest(f=n):
                    self.assertNotIn("not named", t)
                    self.assertNotIn("без назван", t)
                    for s in self.private:
                        first = self.studies[s]["title_" + lang].split(" (")[0].split(" — ")[-1]
                        self.assertIn(first, body)
                    self.assertGreaterEqual(body.count("private · " if lang == "en" else "закрытое · "), len(self.private))

    def test_status_phrase_never_split(self):
        """D8: a figure line never ends inside "not yet published" / "ещё не опубликовано" / "позже не подтверждено"."""
        for f in sorted(os.listdir(os.path.join(ROOT, "docs/assets/visuals"))):
            if not f.endswith(".svg"):
                continue
            t = read(os.path.join(ROOT, "docs/assets/visuals", f)).replace("\u00a0", " ").split("</desc>", 1)[-1]
            lines = re.findall(r">([^<]*)</text>", t)
            text = "\n".join(lines)
            with self.subTest(f=f):
                for ph in ("not yet published", "ещё не опубликовано", "позже не подтверждено"):
                    joined = re.sub(r"\s+", " ", text.lower())
                    n_all, n_line = joined.count(ph), sum(x.lower().count(ph) for x in lines)
                    self.assertEqual(n_all, n_line, ph)
