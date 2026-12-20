"""Filing timeline figure (tools/visuals_timeline.py): dated, no future events, every public event drawn, hidden never."""
import datetime as dt
import os
import re
import sys
import unittest

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
VIS = os.path.join(ROOT, "docs", "assets", "visuals")
FILES = [f"filing-timeline{m}.{lang}.svg" for m in ("", "-mobile") for lang in ("en", "ru")]


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def meta():
    return yaml.safe_load(read(os.path.join(ROOT, "metadata.yaml")))


def texts(svg):
    return " ".join(re.findall(r"<text[^>]*>([^<]*)</text>", svg)).replace("\u00a0", " ")   # RU NBSP glue


class TimelineTest(unittest.TestCase):
    def test_files_and_accessibility(self):
        for f in FILES:
            s = read(os.path.join(VIS, f))
            with self.subTest(f=f):
                self.assertRegex(s, r'<svg[^>]*xml:lang="(en|ru)"[^>]*role="img"')
                self.assertRegex(s, r"<title[ >]")
                self.assertRegex(s, r"<desc[ >]")
                self.assertRegex(s, r'viewBox="0 0 (1000|380) ')
                self.assertNotIn("#34D399", s.upper())

    def test_every_public_event_labelled_no_hidden_no_future(self):
        m = meta()
        check = m["hub"]["check_date"]
        for f in FILES:
            s = read(os.path.join(VIS, f))
            t = texts(s)
            with self.subTest(f=f):
                for a in m["applications"]:
                    if a.get("publish") is not True:
                        self.assertNotIn(a["number"], s)   # hidden / owner-decision entries never drawn
                        continue
                    tr = a["track"]
                    dates = [a["filing_date"], a["stage_as_of"], (tr.get("passed") or {}).get("formal"),
                             tr.get("withdrawn"), tr.get("deadline")]
                    for d in filter(None, dates):
                        self.assertIn(d.isoformat(), t, f"{a['id']}: {d} not labelled")
                    self.assertIn(a["number"], t)
                self.assertIn(check.isoformat(), t)
                for d in re.findall(r"\d{4}-\d{2}-\d{2}", t):
                    self.assertLessEqual(dt.date.fromisoformat(d), check, f"future date {d}")

    def test_withdrawn_and_deadline_wording(self):
        en, ru = read(os.path.join(VIS, FILES[0])), read(os.path.join(VIS, FILES[1]))
        self.assertIn("2026-05-12", texts(en))
        self.assertIn("deemed withdrawn", texts(en))
        self.assertIn("passed, outcome not documented", texts(en))
        self.assertIn("истёк, итог не задокументирован", texts(ru))

    def test_future_event_aborts_build(self):
        import build_visuals as bv
        import visuals_timeline as vt
        a = {"id": "x", "filing_date": dt.date(2026, 1, 1), "stage_as_of": dt.date(2027, 1, 1),
             "track": {"step": "formal", "state": "current"}}
        with self.assertRaises(SystemExit):
            vt.events(a, dt.date(2026, 12, 19), bv)

    def test_axis_starts_at_first_event(self):
        """Art direction P4: no empty months before the first event (axis start = first event - 45 days, 1st)."""
        import visuals_timeline as vt
        apps = [a for a in meta()["applications"] if a.get("publish") is True]
        first = min(d for a in apps for d in vt.raw_dates(a))
        start = vt.axis_start(apps)
        self.assertEqual(start.day, 1)
        self.assertLessEqual(start, first)
        self.assertLess((first - start).days, 80)
        en = read(os.path.join(VIS, FILES[0]))
        self.assertIn(f"Filing timeline, {start:%Y-%m} to", en)

    def test_readme_shows_timeline(self):
        for f, head in (("README.md", "## Timeline"), ("README.ru.md", "## Хронология")):
            s = read(os.path.join(ROOT, f))
            with self.subTest(f=f):
                self.assertIn(head, s)
                self.assertIn("filing-timeline-mobile.", s)
                self.assertLess(s.index("portfolio-map."), s.index(head))


if __name__ == "__main__":
    unittest.main()
