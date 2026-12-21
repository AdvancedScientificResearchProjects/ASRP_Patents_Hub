#!/usr/bin/env python3
"""Write the hub's figures from metadata.yaml: hero banner, portfolio map, one card per application, section icons.

EN + RU, desktop (1000 wide) + phone twin (hero 440 wide, every other figure 380 wide: the widths of the research
hub's phone twins). Every colour, font and size comes from tools/theme/asrp-dark.json (vendored from
ASRP_Research_Hub); no own palette. Every SVG is its own dark card, readable on both GitHub page themes.
The stage of a filing is read from its `track:` field (never parsed from the stage prose). Entries whose `publish:`
is not yes are never drawn and never counted.

Motif: the filing rail. Five stations (preparation, registration, formal exam, substantive exam, decision);
an application is a triangle on the station it has reached. Marks (shape + word, colour never alone):
    triangle = application (current position)   dot = stage passed   dashed ring = not reached
    dashed segment + "?" = next step not documented (every active filing)   x = withdrawn (row muted, number struck)

Semantic colour map (theme tokens; a status colour is never reused as decoration):
    accent2 (violet)   application: triangle, invention box, "applications" chip
    accent (blue)      stage passed (dot); records and links that are not applications (press, US Copyright boxes)
    planned (grey)     not reached (dashed ring), next step not documented (dashes + "?"), words of a withdrawn filing
    blocked (red)      withdrawn: the x mark only (the hero summary chip is the one place its text takes the colour)
    implemented (gold) dates, the check line, caution (disclaimer icon, amber lead, "no effect established")
    verified (green)   banned: reads as "granted" (guard() fails the build)

Writes docs/assets/visuals/:
    hero-banner[-mobile].<lang>.svg      portfolio-map[-mobile].<lang>.svg
    app-<id>[-mobile].<lang>.svg         icons/<name>.svg
    filing-timeline[-mobile].<lang>.svg  (tools/visuals_timeline.py)
    link-map[-mobile].<lang>.svg         (tools/visuals_linkmap.py: invention <-> studies <-> press <-> US Copyright)
    status-panel[-mobile].<lang>.svg     (tools/visuals_dashboard.py)

    python3 tools/build_visuals.py            # write the figures (and remove SVGs no longer generated)
    python3 tools/build_visuals.py --check    # exit 1 if any figure is stale or an extra SVG is present

The build aborts (never clips) when a text falls under the size floor, runs past the canvas, overlaps another text,
or when a guard trips: the `verified` green (reads as "granted"), a filing on the Decision station, or a banned
phrase / personal-data pattern in any figure.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from html import escape
from pathlib import Path

import yaml

import visuals_timeline
import visuals_linkmap   # tools/ (this script's folder) is on sys.path
import visuals_dashboard   # status panel (KPI tiles); uses this module's canvas, marks and guards

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "assets" / "visuals"
THEME = json.loads((ROOT / "tools" / "theme" / "asrp-dark.json").read_text(encoding="utf-8"))
C, FONTS = THEME["colors"], THEME["fonts"]
LANGS = ("en", "ru")

W = 1000            # desktop canvas: at GitHub's ~846 px column, 14-unit text is drawn at 11.8 px (hub minimum 14)
MW_HERO = 440       # = ASRP_Research_Hub hero-banner-mobile width
MW = 380            # = ASRP_Research_Hub card twins: at a 358 px column, 12-unit text is drawn at 11.3 px
FLOOR = {W: 14, MW_HERO: 14, MW: 12}   # hero twin 14 = the research hub's mobile hero minimum
PAD = 8             # no text closer than this to the canvas edge
# Mono stack = the theme's, with fonts that carry Cyrillic and ship with macOS/Windows (Menlo, SF Mono, Courier New)
# placed before the generic: Chrome's generic monospace on macOS has no Cyrillic and falls back to a serif. The theme
# file stays a byte copy of the research hub's. Text with Cyrillic letters is set in the sans stack anyway (cyr()).
MONO = "'DejaVu Sans Mono', Menlo, 'SF Mono', Consolas, 'Liberation Mono', 'Courier New', monospace"
CHIP_FIT = 0.95
CYR = re.compile("[\u0400-\u04ff]")


def cyr(s: str, mono: bool) -> bool:
    """Mono only for Latin/digit strings (dates, numbers, file names); Cyrillic words go in sans."""
    return mono and not CYR.search(s)

BUILD_DATE = None   # hub.build_date from metadata.yaml, set by model()
STEPS = ("preparation", "registration", "formal", "substantive", "decision")
STATES = ("current", "passed_then_unknown", "withdrawn")
BANNED = [r"\bpatented\b", r"granted patent", r"запатентован", r"\bpatent no\b", r"[\w.+-]+@[\w-]+\.[\w.]+",
          r"(?<!\d)\d{12}(?!\d)"]


def fail(msg: str):
    raise SystemExit(f"build_visuals: {msg}")


# ------------------------------------------------------------------ wording
S = {
    "en": dict(
        kicker="ADVANCED SCIENTIFIC RESEARCH PROJECTS · ASRP", mark="ASRP", title="Patents Hub",
        sub="Patent applications by ASRP researchers, filed as individuals —\u00a0not\u00a0patents.",   # NBSP: no orphan
        stations=["Preparation", "Registration", "Formal exam", "Substantive exam", "Decision"],
        rail_cap="Where each application stands",
        chip_apps="{n} applications · {f} families", chip_sub="{n} in substantive exam",
        chip_wd=lambda n: f"{n} withdrawn", asof="As of {d}", hero_asof="Latest stage date {d}",
        key=dict(app="application", passed="stage passed", ring="not reached", q="next step not documented",
                 wd="withdrawn", wd_app="withdrawn application"),
        st_wd_short="+{w} withdrawn",
        st_count="{i} {s}: {n}", st_count_wd="{i} {s}: {n} (+{w} withdrawn)",
        map_title="Applications by stage",
        map_asof="Stage date per filing (right column; latest {d}); not confirmed after",
        map_note="Application ≠ patent. No decision to grant is documented for any filing. None is a certified medical device.",
        col_app="Application", col_date="Stage as of", stations_key="Stations",
        wd_words="Deemed withdrawn {d}", studies="Linked ASRP studies: {n} (ASRP_Research_Hub)", studies_ne="Linked ASRP studies: {n} (none establishes an effect)", studies_none="Linked ASRP studies: none",
        two_filings="{n} separate filings per office documents",
        kinds={"national": "national", "PCT": "PCT"}, kind_desc={"national": "National", "PCT": "PCT"},
        not_patent="Application, not a patent",
        med="Not a certified medical device", alias="Incoming no. {x} (inferred equivalence) — not a patent number", stage="STAGE",
        foot="Source of truth: metadata.yaml · generated by tools/build_visuals.py",
        hero_desc=("ASRP Patents Hub: {n} patent applications (not patents) in {f} families by stage; stage dates per filing, latest {d} — "
                   "{s} in substantive examination, {fo} at or past formal examination, {w} deemed withdrawn; "
                   "no decision documented. Applications by ASRP researchers, filed as individuals."),
        filing="{num} ({short}, {kind}): {stage}; as of {d}{wd}",
        wd_suffix=" (withdrawn)", rail_desc="Stations: {st}.",
        card_desc="{num} — {short}; family: {fam}. {kind} application, not a patent. Stage: {stage}. {nca}",
        after_deadline="Status after the {d} reply deadline: unknown", deadline_passed="Reply deadline {d} has passed; outcome unknown",
        studies_desc="Linked ASRP studies: {n}.", studies_desc_ne="Linked ASRP studies: {n} (none establishes an effect).",
    ),
    "ru": dict(
        kicker="ПЕРСПЕКТИВНЫЕ НАУЧНО-ИССЛЕДОВАТЕЛЬСКИЕ РАЗРАБОТКИ", mark="ПНИР", title="Патентный хаб",
        sub="Патентные заявки исследователей ASRP, поданные физическими лицами,\u00a0— не\u00a0патенты.",   # NBSP keeps the dash off a line start; a short unbreakable tail wraps evenly
        stations=["Подготовка", "Регистрация", "Формальная экспертиза", "Экспертиза по\u00a0существу", "Решение"],
        rail_cap="Где стоит каждая заявка",
        chip_apps="заявок: {n} · семейств: {f}", chip_sub="на экспертизе по существу: {n}",
        chip_wd=lambda n: f"отозвана: {n}" if n == 1 else f"отозваны: {n}", asof="На {d}",
        hero_asof="Последняя дата стадии {d}",
        key=dict(app="заявка", passed="стадия пройдена", ring="не достигнута", q="следующий шаг не задокументирован",
                 wd="отозвана", wd_app="отозванная заявка"),
        st_wd_short="+{w} отозвана",
        st_count="{i} {s}: {n}", st_count_wd="{i} {s}: {n} (+{w} отозвана)",
        map_title="Заявки по стадиям",
        map_asof="Дата стадии у каждой подачи (правая колонка; последняя {d}); позже не подтверждено",
        map_note="Заявка ≠ патент. Решение о выдаче не задокументировано ни по одной заявке. Ни одна не является сертифицированным медизделием.",   # 4 even lines on a phone (D10)
        col_app="Заявка", col_date="Стадия на", stations_key="Станции",
        wd_words="Считается отозванной с {d}", studies="Связанных исследований ASRP: {n} (ASRP_Research_Hub)", studies_ne="Связанных исследований ASRP: {n} (ни одно не устанавливает эффект)", studies_none="Связанных исследований ASRP: нет",
        two_filings="{n} отдельные подачи по документам ведомства",
        kinds={"national": "национальная", "PCT": "PCT"}, kind_desc={"national": "национальная", "PCT": "PCT"},
        not_patent="Заявка, а не патент",
        med="Не сертифицированное медизделие", alias="Входящий № {x} (выведенное соответствие) — не номер патента", stage="СТАДИЯ",
        foot="Источник истины: metadata.yaml · генерирует tools/build_visuals.py",
        hero_desc=("Патентный хаб ASRP: {n} патентных заявок (не патентов) в {f} семействах по стадиям; дата стадии у каждой подачи, последняя {d} — "
                   "на экспертизе по существу: {s}; на формальной экспертизе или после неё: {fo}; считается "
                   "отозванной: {w}; решений не задокументировано. Заявки исследователей ASRP, поданные как "
                   "физическими лицами."),
        filing="{num} ({short}, {kind}): {stage}; на {d}{wd}",
        wd_suffix=" (отозвана)", rail_desc="Станции: {st}.",
        card_desc="{num} — {short}; family: {fam}. Заявка ({kind}), а не патент. Стадия: {stage}. {nca}",
        after_deadline="Статус после срока ответа {d}: неизвестен", deadline_passed="Срок ответа {d} истёк; итог неизвестен",
        studies_desc="Связанных исследований ASRP: {n}.", studies_desc_ne="Связанных исследований ASRP: {n} (ни одно не устанавливает эффект).",
    ),
}


# ------------------------------------------------------------------ measuring (conservative, DejaVu-class)
WIDE = set("MWЖШЩЮФЫmwжшщюфы")
NARROW = set(" \u00a0.,:;'|!il·()[]/-1")   # NBSP advances like a space (visual-review-7 D8)


def width(s: str, size: float, bold=False, mono=False, ls=0.0) -> float:
    """Estimated advance width; errs wide (DejaVu Sans is the first and widest font of the theme stack)."""
    if mono:
        return len(s) * size * 0.61 + ls * len(s)
    w = 0.0
    for ch in s:
        if ch in NARROW:
            w += 0.36
        elif ch in WIDE:
            w += 0.98
        elif ch.isupper():
            w += 0.82 if "\u0400" <= ch <= "\u04ff" else 0.74
        elif "\u0400" <= ch <= "\u04ff":
            w += 0.62
        elif ch.isdigit():
            w += 0.64
        else:
            w += 0.6
    return (w * (1.08 if bold else 1.0) * size + ls * len(s)) * 1.03


RU_SHORT = re.compile(r"(?:(?<=[\s(«])|^)(в|во|с|со|к|о|об|и|а|у|по|на|не|ни|от|из|до|за)\s", re.I)


def wrap(s: str, size: float, max_w: float, bold=False, mono=False, ls=0.0) -> list[str]:
    if CYR.search(s):   # a Russian line never ends on a short preposition / particle: glue it to the next word
        s = RU_SHORT.sub(lambda m: m[1] + "\u00a0", s)
        s = re.sub("([Пп]озже) не\u00a0", "\\1\u00a0не\u00a0", s)   # "позже не подтверждено" is one phrase (visual-review-7 D8)
    lines, cur = [], ""
    for word in (w for w in s.split(" ") if w):   # split on plain spaces only: NBSP keeps "3 Formal" together
        cand = f"{cur} {word}".strip()
        if cur and width(cand, size, bold, mono, ls) > max_w:
            lines.append(cur)
            cur = word
        else:
            cur = cand
    lines += [cur] if cur else []
    # orphan guard (visual-review-6 D6): a last line of one word takes the previous line's last word, when the previous
    # line keeps two or more words and the new last line still fits; the line count never changes
    # (a last line glued with NBSP is a phrase on purpose, e.g. "(per ASRP_Research_Hub)", and stays)
    if len(lines) > 1 and " " not in lines[-1] and "\u00a0" not in lines[-1] and lines[-2].count(" ") >= 2:
        head, last = lines[-2].rsplit(" ", 1)
        if width(f"{last} {lines[-1]}", size, bold, mono, ls) <= max_w:
            lines[-2:] = [head, f"{last} {lines[-1]}"]
    return lines


def flat(s) -> str:
    return " ".join(str(s).split())


# ------------------------------------------------------------------ canvas with floor / overflow / overlap guard
class Canvas:
    def __init__(self, w: int, name: str):
        self.w, self.name, self.o, self.boxes = w, name, [], []
        self.lang = name.rsplit(".", 1)[1]

    def raw(self, s: str):
        self.o.append(s)

    def text(self, x, y, s, size, anchor="start", weight=400, fill=None, mono=False, ls=0.0, halo=None) -> float:
        """halo = a token colour drawn as a stroke behind the glyphs (paint-order), so a grid line never runs through
        the text."""
        s = str(s)
        mono = cyr(s, mono)
        if size < FLOOR[self.w]:
            fail(f"{self.name}: text '{s}' size {size} under floor {FLOOR[self.w]}")
        wd = width(s, size, weight >= 600, mono, ls)
        x0 = x if anchor == "start" else x - wd if anchor == "end" else x - wd / 2
        if x0 < PAD or x0 + wd > self.w - PAD:
            fail(f"{self.name}: text '{s}' overflows ({x0:.0f}..{x0 + wd:.0f} of {self.w})")
        self.boxes.append((x0, y - size * 0.76, x0 + wd, y + size * 0.2, s))
        fam = MONO if mono else FONTS["sans"]
        extra = f' letter-spacing="{ls}"' if ls else ""
        if halo:
            extra += f' paint-order="stroke" stroke="{halo}" stroke-width="4" stroke-linejoin="round"'
        self.o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" '
                      f'text-anchor="{anchor}" font-family="{escape(fam)}" fill="{fill or C["text"]}"{extra}>'
                      f'{escape(s, quote=False)}</text>')
        return wd

    def block(self, x, y, s, size, max_w, lh, weight=400, fill=None, mono=False, ls=0.0, max_lines=None,
              halo=None) -> float:
        """Wrapped text from baseline y; returns the baseline after the last line + lh."""
        mono = cyr(s, mono)   # decided for the whole block, so a wrapped Latin tail does not switch font
        lines = wrap(s, size, max_w, weight >= 600, mono, ls)
        if max_lines and len(lines) > max_lines:
            fail(f"{self.name}: '{s[:40]}…' needs {len(lines)} lines, budget {max_lines}")
        for ln in lines:
            self.text(x, y, ln, size, "start", weight, fill, mono, ls, halo)
            y += lh
        return y

    def finish(self, h: float, title: str, desc: str) -> str:
        h = int(round(h))
        b = self.boxes
        for i in range(len(b)):
            if b[i][3] > h - 4:
                fail(f"{self.name}: text '{b[i][4]}' below the canvas bottom ({b[i][3]:.0f} > {h})")
            for j in range(i + 1, len(b)):
                p, q = b[i], b[j]
                if p[0] < q[2] - 1 and q[0] < p[2] - 1 and p[1] < q[3] - 1 and q[1] < p[3] - 1:
                    fail(f"{self.name}: texts overlap: '{p[4]}' / '{q[4]}'")
        return head(self.w, h, title, desc, self.lang) + "".join(self.o) + "</svg>\n"


def head(w: int, h: int, title: str, desc: str, lang: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xml:lang="{lang}" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-labelledby="t d"><title id="t">{escape(title, quote=False)}</title>'
            f'<desc id="d">{escape(desc, quote=False)}</desc>'
            f'<defs><linearGradient id="bgg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{C["bg"]}"/>'
            f'<stop offset="1" stop-color="{C["bg2"]}"/></linearGradient></defs>'
            f'<rect x="0" y="0" width="{w}" height="{h}" rx="18" fill="{C["bg"]}"/>'
            f'<rect x="0" y="0" width="{w}" height="{h}" rx="18" fill="url(#bgg)"/>')


# ------------------------------------------------------------------ marks
def tri(x, y, r, hollow=False) -> str:
    d = f"M{x:.1f} {y - r * 1.2:.1f}L{x + r * 1.15:.1f} {y + r * 0.9:.1f}L{x - r * 1.15:.1f} {y + r * 0.9:.1f}Z"
    if hollow:
        return f'<path d="{d}" fill="{C["bg"]}" stroke="{C["planned"]}" stroke-width="1.6" stroke-linejoin="round"/>'
    return f'<path d="{d}" fill="{C["accent2"]}"/>'


def dot(x, y, r=6, col=None) -> str:
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col or C["accent"]}"/>'


def ring(x, y, r=6) -> str:
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{C["bg"]}" stroke="{C["planned"]}" stroke-width="1.6" '
            f'stroke-dasharray="3 2.4"/>')


def cross(x, y, r=6) -> str:
    return (f'<path d="M{x - r:.1f} {y - r:.1f}L{x + r:.1f} {y + r:.1f}M{x + r:.1f} {y - r:.1f}L{x - r:.1f} {y + r:.1f}" '
            f'stroke="{C["blocked"]}" stroke-width="2.2" stroke-linecap="round"/>')


def seg(xa, xb, y, dashed=False, col=None) -> str:
    if xb - xa <= 0:
        return ""
    if dashed:
        return (f'<path d="M{xa:.1f} {y:.1f}H{xb:.1f}" stroke="{col or C["planned"]}" stroke-width="1.6" '
                f'stroke-dasharray="4 3"/>')
    return f'<path d="M{xa:.1f} {y:.1f}H{xb:.1f}" stroke="{col or C["muted"]}" stroke-width="2"/>'


def icon_at(name: str, x, y, size) -> str:
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({size / 64:.4f})">{ICON_BODY[name]()}</g>'


def key_glyph(kind: str, x, y) -> str:
    return {"app": tri(x, y + 1, 6), "passed": dot(x, y, 5), "ring": ring(x, y, 5.5), "wd": cross(x, y, 5),
            "q": seg(x - 9, x + 9, y, True)}[kind]


def mark_key(cv: Canvas, lang, x0, y, maxx, size, hero=False) -> float:
    """Key of the rail marks (wraps); returns the baseline of its last line. On the hero the withdrawn filing is a
    hollow triangle + x under its station, so the key shows that pair."""
    k = S[lang]["key"]
    x = x0
    for kind in ("app", "passed", "ring", "q", "wd"):
        label = k[kind] if kind != "q" else "? " + k[kind]
        gw = 22
        if kind == "wd" and hero:
            label, gw = k["wd_app"], 36
        wd = gw + width(label, size)
        if x > x0 and x + wd > maxx:
            x, y = x0, y + size + 9
        gy = y - size * 0.32
        if kind == "wd" and hero:
            cv.raw(tri(x + 7, gy + 1, 6, hollow=True) + cross(x + 23, gy, 4.5))
        else:
            cv.raw(key_glyph(kind, x + 8, gy))
        cv.text(x + gw, y, label, size, fill=C["muted"])
        x += wd + 16
    return y


def chip(cv: Canvas, x, yc, label, col, size, glyph=None, mono=False, rect=False, bold=True, text_col=None,
         gw=18) -> float:
    """Rounded chip (rectangular pill if rect) with an optional leading mark gw wide; returns its width. yc = centre."""
    h = size + 14
    gx = gw if glyph else 0
    bold = bold and not mono          # a mono pill (dates) stays regular weight even when set in sans for Cyrillic
    mono = cyr(label, mono)
    # width() errs wide for DejaVu; Helvetica/Arial (what most GitHub readers get) is ~15 % narrower. 0.95 x estimate
    # still holds DejaVu inside the 8 px side padding and trims the empty tail the Helvetica reader saw.
    wd = width(label, size, bold, mono) * (1.0 if mono else CHIP_FIT) + 16 + gx + (1 if glyph else 0)   # mono estimate (0.61 em) is exact
    rx = 6 if rect else h / 2
    cv.raw(f'<rect x="{x:.1f}" y="{yc - h / 2:.1f}" width="{wd:.1f}" height="{h}" rx="{rx}" fill="{C["bg"]}" '
           f'stroke="{col}" stroke-width="{1.4 if rect else 1.2}"/>')   # full-opacity token edge, no blended colour
    if glyph:
        cv.raw(glyph(x + 16, yc))
    cv.text(x + 9 + gx, yc + size * 0.36, label, size, weight=700 if bold else 400,
            fill=text_col or col, mono=mono)
    return wd


# ------------------------------------------------------------------ data
def no_effect(s: dict) -> bool:
    """True only where metadata.yaml records that the research hub's own text says so (no_effect: true)."""
    return bool(s.get("no_effect"))


def model():
    m = yaml.safe_load((ROOT / "metadata.yaml").read_text(encoding="utf-8"))
    apps = [a for a in m["applications"] if a.get("publish") is True]
    rh = (m.get("research_hub") or {}).get("studies") or {}
    global BUILD_DATE
    BUILD_DATE = m["hub"]["build_date"]
    for a in apps:
        tr = a.get("track")
        if not tr:
            fail(f"{a['id']}: no track: field")
        if tr.get("step") == "decision":
            fail(f"{a['id']}: a filing on the Decision station (no decision is documented)")
        if tr.get("step") not in STEPS[1:4] or tr.get("state") not in STATES:
            fail(f"{a['id']}: track {tr} outside the schema")
        a["k"] = STEPS.index(tr["step"])
        a["wd"] = tr["state"] == "withdrawn"
        sl = a["links"].get("research_hub_studies") or []
        a["no_effect"] = bool(sl) and all(no_effect(rh.get(x) or {}) for x in sl)
    fams = []
    for f in m["families"]:
        fa = [a for a in apps if a["family"] == f["id"]]
        if fa:
            studies = []
            for a in fa:
                studies += [s for s in a["links"].get("research_hub_studies") or [] if s not in studies]
            fams.append({**f, "apps": fa, "n_studies": len(studies),   # counts only: some studies are private
                         "no_effect": bool(studies) and all(no_effect(rh.get(x) or {}) for x in studies)})
    asof = max(a["stage_as_of"] for a in apps).isoformat()
    return apps, fams, asof


def model_hub() -> dict:
    return yaml.safe_load((ROOT / "metadata.yaml").read_text(encoding="utf-8"))["hub"]


def stats(apps):
    act = [a for a in apps if not a["wd"]]
    return dict(n=len(apps), s=sum(1 for a in act if a["k"] == 3), fo=sum(1 for a in act if a["k"] == 2),
                w=sum(1 for a in apps if a["wd"]))


def filing_line(lang, a):
    t = S[lang]
    return t["filing"].format(num=a["number"], short=a[f"short_{lang}"], kind=t["kinds"][a["kind"]],
                              stage=flat(a[f"stage_{lang}"]), d=a["stage_as_of"].isoformat(),
                              wd=t["wd_suffix"] if a["wd"] else "")


def hero_desc(lang, apps, fams, asof):
    t, st = S[lang], stats(apps)
    return (t["hero_desc"].format(n=st["n"], f=len(fams), d=asof, s=st["s"], fo=st["fo"], w=st["w"]) + " "
            + t["rail_desc"].format(st=", ".join(t["stations"])) + " "
            + "; ".join(filing_line(lang, a) for a in apps) + ".")


# ------------------------------------------------------------------ the filing rail (hero, aggregated)
def rail(cv: Canvas, lang, apps, x0, dx, y, r, pitch, label_size, numbers_only) -> float:
    """Stations on one rail; active applications stacked above their station, the withdrawn one below it."""
    t = S[lang]
    act = [a for a in apps if not a["wd"]]
    top = max(a["k"] for a in act)
    for i in range(4):
        cv.raw(seg(x0 + i * dx, x0 + (i + 1) * dx, y, dashed=i >= top))
    for i in range(5):
        x = x0 + i * dx
        cv.raw(dot(x, y, 6) if i <= top else ring(x, y, 7))
        for j, a in enumerate(a for a in act if a["k"] == i):
            ty = y - 26 - j * pitch
            cv.raw(tri(x, ty, r))
            # "?" = next step not documented: true of every active filing (visual-review-3 D2)
            cv.raw(seg(x + r + 5, x + dx * 0.48, ty, True))
            cv.text(x + dx * 0.48 + 9, ty + 5, "?", 15, "middle", 700, C["planned"])
        for a in (a for a in apps if a["wd"] and a["k"] == i):
            cv.raw(tri(x - 10, y + 24, r - 1, hollow=True) + cross(x + 11, y + 24, 5.5))
    ly = y + 56
    if numbers_only:
        for i in range(5):
            cv.text(x0 + i * dx, ly, str(i + 1), label_size, "middle", 700, C["muted"])
        return ly
    end = ly
    for i in range(5):
        yy = ly
        for ln in wrap(t["stations"][i], label_size, dx - 8, True):
            cv.text(x0 + i * dx, yy, ln, label_size, "middle", 700, C["muted"])
            yy += label_size + 3
        end = max(end, yy)
    cy = end + 8
    low = cy
    for i in range(5):
        cv.text(x0 + i * dx, cy, str(sum(1 for a in act if a["k"] == i)), 16, "middle", 700, C["text"])
        w = sum(1 for a in apps if a["wd"] and a["k"] == i)
        if w:   # same fact as the phone twin: "0 (+1 withdrawn)"
            cv.text(x0 + i * dx, cy + 19, t["st_wd_short"].format(w=w), 14, "middle", 400, C["planned"])
            low = cy + 19
    return low


def station_counts(cv: Canvas, lang, apps, x, y, size, max_w, lh) -> float:
    t = S[lang]
    for i, s in enumerate(t["stations"]):
        n = sum(1 for a in apps if not a["wd"] and a["k"] == i)
        w = sum(1 for a in apps if a["wd"] and a["k"] == i)
        y = cv.block(x, y, (t["st_count_wd"] if w else t["st_count"]).format(i=i + 1, s=s, n=n, w=w), size, max_w,
                     lh, fill=C["muted"])
    return y


def hero_chips(cv: Canvas, lang, apps, fams, asof, x0, y, maxx, one_per_row) -> float:
    t, st = S[lang], stats(apps)
    items = [(t["chip_apps"].format(n=st["n"], f=len(fams)), C["accent2"], lambda x, yy: tri(x, yy + 1, 6)),
             (t["chip_sub"].format(n=st["s"]), C["accent"], lambda x, yy: dot(x, yy, 5)),
             (t["chip_wd"](st["w"]), C["blocked"], lambda x, yy: cross(x, yy, 5))]
    x = x0
    for label, col, g in items:
        wd = width(label, 14, True) * CHIP_FIT + 34
        if x > x0 and (one_per_row or x + wd > maxx):
            x, y = x0, y + 40
        x += chip(cv, x, y + 15, label, col, 14, glyph=g) + 10
    chip(cv, x0, y + 55, t["hero_asof"].format(d=asof), C["implemented"], 14, mono=True, rect=True, text_col=C["text"])
    return y + 70


def hero(lang, apps, fams, asof):
    t = S[lang]
    cv = Canvas(W, f"hero-banner.{lang}")
    cv.text(36, 46, t["rail_cap"], 15, weight=700, fill=C["muted"])
    cy = rail(cv, lang, apps, 72, 112, 190, 8, 24, 14, False)
    ky = mark_key(cv, lang, 36, cy + 38, 552, 14, hero=True)
    x0 = 588
    y = 64
    for ln in wrap(t["kicker"], 14, W - x0 - 70, True, ls=1.5):
        cv.text(x0, y, ln, 14, weight=700, fill=C["accent2"], ls=1.5)
        y += 20
    ts = 44
    while width(t["title"], ts, True) > W - x0 - 32:
        ts -= 2
    cv.text(x0, y + 34, t["title"], ts, weight=700)
    y = cv.block(x0, y + 66, t["sub"], 16, W - x0 - 28, 21, fill=C["muted"], max_lines=4)
    y = hero_chips(cv, lang, apps, fams, asof, x0, y + 2, W - 24, False)
    cv.text(W - 28, 40, t["mark"], 15, "end", 700, C["accent"])
    return cv.finish(max(340, y + 26, ky + 26), f"ASRP {t['title']}", hero_desc(lang, apps, fams, asof))


def hero_mobile(lang, apps, fams, asof):
    t = S[lang]
    cv = Canvas(MW_HERO, f"hero-banner-mobile.{lang}")
    P = 20
    cv.text(MW_HERO - P, 36, t["mark"], 15, "end", 700, C["accent"])
    y = 36
    for ln in wrap(t["kicker"], 14, MW_HERO - 2 * P - 64, True, ls=1.2):
        cv.text(P, y, ln, 14, weight=700, fill=C["accent2"], ls=1.2)
        y += 19
    cv.text(P, y + 30, t["title"], 34, weight=700)
    y = cv.block(P, y + 60, t["sub"], 14, MW_HERO - 2 * P, 19, fill=C["muted"], max_lines=4)
    y = cv.block(P, y + 14, t["rail_cap"], 14, MW_HERO - 2 * P, 19, weight=700, fill=C["muted"])
    ny = rail(cv, lang, apps, 50, 85, y + 76, 7, 22, 14, True)
    y = station_counts(cv, lang, apps, P, ny + 30, 14, MW_HERO - 2 * P, 20)
    y = mark_key(cv, lang, P, y + 8, MW_HERO - P, 14, hero=True)
    y = hero_chips(cv, lang, apps, fams, asof, P, y + 16, MW_HERO - P, True)
    return cv.finish(y + 24, f"ASRP {t['title']}", hero_desc(lang, apps, fams, asof))


# ------------------------------------------------------------------ one application on its own track
def track(cv: Canvas, lang, a, x0, dx, y, r=6, words=True, qsize=15, qdy=-7):
    """Stations passed (dot), current (triangle) or withdrawn (x), not reached (dashed ring); '?' = next step not documented."""
    k = a["k"]
    for i in range(4):
        xa, xb = x0 + i * dx, x0 + (i + 1) * dx
        if i < k:
            cv.raw(seg(xa, xb, y, col=C["planned"] if a["wd"] else None))
        elif not a["wd"]:
            cv.raw(seg(xa + r + 3, xb - r - 3, y, True))   # `planned`: a meaningful mark, never `border`
    if not a["wd"]:   # "?" = next step not documented: true of every active filing (visual-review-3 D2)
        cv.text(x0 + (k + 0.5) * dx, y + qdy, "?", qsize, "middle", 700, C["planned"])
    for i in range(5):
        x = x0 + i * dx
        if i < k:
            cv.raw(dot(x, y, r, C["planned"] if a["wd"] else None))
        elif i == k:
            cv.raw(cross(x, y, r) if a["wd"] else tri(x, y + 1, r + 2))
        elif not a["wd"]:
            cv.raw(ring(x, y, r))
    if a["wd"] and words:
        cv.text(x0 + k * dx + r + 12, y + 5, S[lang]["wd_words"].format(d=a["stage_as_of"].isoformat()), 14,
                fill=C["planned"])


def number(cv: Canvas, x, y, a, size) -> float:
    col = C["planned"] if a["wd"] else C["text"]
    wd = cv.text(x, y, a["number"], size, weight=700, fill=col, mono=True)
    if a["wd"]:
        cv.raw(f'<path d="M{x - 2:.1f} {y - size * 0.30:.1f}H{x + wd + 2:.1f}" stroke="{C["planned"]}" stroke-width="1"/>')
    return wd


def kind_chip(cv: Canvas, lang, x, yc, a, size) -> float:
    return chip(cv, x, yc, S[lang]["kinds"][a["kind"]], C["planned"] if a["wd"] else C["accent"], size, bold=False)


def station_header(cv: Canvas, lang, x0, dx, y, size) -> float:
    end = y
    for i, s in enumerate(S[lang]["stations"]):
        yy = y
        for ln in wrap(s, size, dx - 8, True):
            cv.text(x0 + i * dx, yy, ln, size, "middle", 700, C["muted"])
            yy += size + 3
        end = max(end, yy)
    return end


# ------------------------------------------------------------------ figure header (one for every data figure)
KICKER = {"en": "ASRP PATENTS HUB", "ru": "ПАТЕНТНЫЙ ХАБ ASRP"}
LEAD_MAX = 760      # desktop lead measure: ~85 characters at 15 units


def fig_header(cv: Canvas, x, w, title, lead, mobile=False) -> float:
    """Kicker, title, amber lead: the same header on the portfolio map, timeline, link map and status panel.
    Returns the baseline after the lead + its line height."""
    k = KICKER[cv.lang]
    if mobile:
        y = cv.block(x, 32, k, 12, w, 17, weight=700, fill=C["accent2"], ls=1.2)
        y = cv.block(x, y + 14, title, 22, w, 28, weight=700)
        return cv.block(x, y, lead, 13, w, 18, weight=700, fill=C["implemented"])
    cv.text(x, 38, k, 14, weight=700, fill=C["accent2"], ls=1.5)
    cv.text(x, 72, title, 26, weight=700)
    return cv.block(x, 98, lead, 15, min(w, LEAD_MAX), 20, weight=700, fill=C["implemented"])


# ------------------------------------------------------------------ portfolio map
def map_desc(lang, apps, fams, asof):
    t = S[lang]
    parts = [f"{t['map_title']}. {t['map_asof'].format(d=asof)}. {t['map_note']}",
             t["rail_desc"].format(st=", ".join(t["stations"]))]
    for f in fams:
        line = f"{f['name_' + lang]}: " + "; ".join(filing_line(lang, a) for a in f["apps"]) + "."
        if len(f["apps"]) > 1:
            line += " " + t["two_filings"].format(n=len(f["apps"])) + "."
        line += " " + (t["studies_desc_ne" if f["no_effect"] else "studies_desc"].format(n=f["n_studies"])
                       if f["n_studies"] else t["studies_none"] + ".")
        parts.append(line)
    return " ".join(parts)


def note_strip(cv: Canvas, lang, x, y, w, size, lh) -> float:
    lines = wrap(S[lang]["map_note"], size, (w - 56) / CHIP_FIT, True)   # as chips: width() errs wide (R8)
    h = 18 + lh * len(lines)
    cv.raw(f'<rect x="{x}" y="{y:.0f}" width="{w}" height="{h}" rx="10" fill="{C["panel"]}" stroke="{C["border"]}"/>')
    cv.raw(icon_at("disclaimer", x + 10, y + h / 2 - 12, 24))
    yy = y + 9 + lh * 0.78
    for ln in lines:
        cv.text(x + 44, yy, ln, size, weight=700)
        yy += lh
    return y + h


# portfolio-map rows (visual-review-4 V2): kind chip centre, short-name baseline, desktop row height (units of the row top)
CHIP_YC, NAME_Y, NAME_Y_M, ROW_H = 16, 51, 48, 62


def family_notes(lang, f) -> list[str]:
    t = S[lang]
    out = []
    if len(f["apps"]) > 1:
        out.append(t["two_filings"].format(n=len(f["apps"])))
    out.append(t["studies_ne" if f["no_effect"] else "studies"].format(n=f["n_studies"]) if f["n_studies"] else t["studies_none"])
    return out


def portfolio(lang, apps, fams, asof):
    t = S[lang]
    cv = Canvas(W, f"portfolio-map.{lang}")
    y = fig_header(cv, 28, W - 56, t["map_title"], t["map_asof"].format(d=asof))
    y = note_strip(cv, lang, 28, y - 6, W - 56, 14, 20) + 34
    x0, dx = 366, 114
    cv.text(28, y, t["col_app"], 14, weight=700, fill=C["muted"])
    cv.text(972, y, t["col_date"], 14, "end", 700, C["muted"])
    y = station_header(cv, lang, x0, dx, y, 14) + 2
    cv.raw(f'<path d="M28 {y:.0f}H972" stroke="{C["border"]}"/>')
    y += 30
    for f in fams:
        y = cv.block(28, y, f["name_" + lang], 14, W - 56, 19, weight=700, fill=C["muted"]) - 8
        for a in f["apps"]:
            # the chip spans y+2..y+30; the name's cap top (baseline - 0.72 em) sits 11 units below it (>= 8 px at an
            # 846-px column, visual-review-4 V2; tests/test_hub.py measures it)
            cv.raw(f'<rect x="20" y="{y:.0f}" width="{W - 40}" height="{ROW_H}" rx="8" fill="{C["panel"]}"/>')
            nw = number(cv, 36, y + 21, a, 14)
            kind_chip(cv, lang, 36 + nw + 10, y + CHIP_YC, a, 14)
            cv.text(36, y + NAME_Y, a["short_" + lang], 14, fill=C["planned"] if a["wd"] else C["text"])
            track(cv, lang, a, x0, dx, y + 31)
            cv.text(972, y + 35, a["stage_as_of"].isoformat(), 14, "end", fill=C["muted"], mono=True)
            y += ROW_H + 6
        notes = family_notes(lang, f)
        y += 12
        for e in notes:
            y = cv.block(36, y, e, 14, W - 72, 18, fill=C["muted"])
        y += 16 if notes else 22
    y = mark_key(cv, lang, 28, y + 4, W - 28, 14)
    cv.raw(f'<path d="M28 {y + 16:.0f}H972" stroke="{C["border"]}"/>')
    y = cv.block(28, y + 40, t["foot"], 14, W - 56, 18, fill=C["muted"], mono=True)
    return cv.finish(y + 4, t["map_title"], map_desc(lang, apps, fams, asof))


def portfolio_mobile(lang, apps, fams, asof):
    t = S[lang]
    cv = Canvas(MW, f"portfolio-map-mobile.{lang}")
    P = 16
    y = fig_header(cv, P, MW - 2 * P, t["map_title"], t["map_asof"].format(d=asof), mobile=True)
    y = note_strip(cv, lang, P, y - 4, MW - 2 * P, 13, 18) + 26
    key = f"{t['stations_key']}: " + " · ".join(f"{i + 1}\u00a0{s}".replace(" ", "\u00a0") for i, s in enumerate(t["stations"]))
    y = cv.block(P, y, key, 12, MW - 2 * P, 17, fill=C["muted"])
    y = mark_key(cv, lang, P, y + 4, MW - P, 12) + 32
    x0, dx = 40, 52
    for f in fams:
        y = cv.block(P, y, f["name_" + lang], 13, MW - 2 * P, 18, weight=700, fill=C["muted"]) - 8
        for a in f["apps"]:
            h = 110 if a["wd"] else 94   # track 6 px lower than the short name's line: the "?" clears it
            cv.raw(f'<rect x="{P - 6}" y="{y:.0f}" width="{MW - 2 * P + 12}" height="{h}" rx="8" fill="{C["panel"]}"/>')
            nw = number(cv, P + 6, y + 21, a, 13)
            kind_chip(cv, lang, P + 6 + nw + 8, y + CHIP_YC, a, 12)   # chip y+3..y+29; name cap top ~y+38.6
            cv.text(P + 6, y + NAME_Y_M, a["short_" + lang], 13, fill=C["planned"] if a["wd"] else C["text"])
            track(cv, lang, a, x0, dx, y + 76, r=5, words=False, qsize=13)
            cv.text(MW - P - 4, y + 80, a["stage_as_of"].isoformat(), 12, "end", fill=C["muted"], mono=True)
            if a["wd"]:
                cv.text(P + 6, y + 101, t["wd_words"].format(d=a["stage_as_of"].isoformat()), 12, fill=C["planned"])
            y += h + 8
        notes = family_notes(lang, f)
        y += 10
        for e in notes:
            y = cv.block(P, y, e, 12, MW - 2 * P, 17, fill=C["muted"])
        y += 18 if notes else 6
    cv.raw(f'<path d="M{P} {y - 8:.0f}H{MW - P}" stroke="{C["border"]}"/>')
    y = cv.block(P, y + 14, t["foot"], 12, MW - 2 * P, 17, fill=C["muted"], mono=True)
    return cv.finish(y + 2, t["map_title"], map_desc(lang, apps, fams, asof))


# ------------------------------------------------------------------ application cards
def deadline_text(t, a) -> str:
    """'has passed' when the office deadline lies before the fixed hub.build_date (no wall-clock time)."""
    d = a["track"]["deadline"]
    return t["deadline_passed" if d < BUILD_DATE else "after_deadline"].format(d=d.isoformat())


def card_deadline(lang, a):
    """The deadline line of a card, or None when the stage sentence already states that deadline (said once per card,
    visual-review-3 D7)."""
    d = a["track"].get("deadline")
    if not d or d.isoformat() in flat(a["stage_" + lang]):
        return None
    return deadline_text(S[lang], a)


def card_desc(lang, a, fam):
    t = S[lang]
    d = t["card_desc"].format(num=a["number"], short=a["short_" + lang], fam=fam["name_" + lang],
                              kind=t["kind_desc"][a["kind"]], stage=flat(a["stage_" + lang]),
                              nca=flat(a["not_confirmed_after_" + lang]))
    for k in ("medical_disclaimer_", "scope_note_"):
        if a.get(k + lang):
            d += " " + flat(a[k + lang])
    if card_deadline(lang, a):
        d += " " + card_deadline(lang, a) + "."
    for x in [y["value"] for y in a.get("inferred_numbers") or []]:
        d += " " + t["alias"].format(x=x) + "."
    n = len(a["links"].get("research_hub_studies") or [])
    if n:
        d += " " + t["studies_desc_ne" if a["no_effect"] else "studies_desc"].format(n=n)
    return d


def card_chips(cv: Canvas, lang, a, x0, y, maxx, size) -> float:
    """Kind, 'application, not a patent' and (if set) 'not a certified medical device' chips; wraps; returns last centre y."""
    t = S[lang]
    items = [(t["kinds"][a["kind"]], C["planned"] if a["wd"] else C["accent"], None, False),
             (t["not_patent"], C["planned"], None, True)]
    if a.get("medical_disclaimer_" + lang) and a.get("medical_chip", True):
        # 16-px warning icon at x+8..x+24 and the label from x+31: a 7-px gap, not 2 (visual-review-2 R4)
        items.append((t["med"], C["implemented"], lambda x, yy: icon_at("disclaimer", x - 8, yy - 8, 16), True))
    x = x0
    for label, col, g, bold in items:
        wd = width(label, size, bold) * CHIP_FIT + 16 + (22 if g else 0)
        if x > x0 and x + wd > maxx:
            x, y = x0, y + size + 22
        x += chip(cv, x, y, label, col, size, glyph=g, bold=bold, gw=22) + 8
    return y


def card(lang, a, fam):
    t = S[lang]
    cv = Canvas(W, f"app-{a['id']}.{lang}")
    nw = number(cv, 44, 62, a, 20)
    y = card_chips(cv, lang, a, 44 + nw + 16, 55, W - 40, 14)
    sx = 590
    y = cv.block(44, y + 38, fam["name_" + lang], 16, sx - 68, 21)   # left column only: never under STAGE (visual-review-5 W2)
    x0, dx = 76, 110
    ry = y + 24
    track(cv, lang, a, x0, dx, ry, r=7, words=False)   # the stage text beside it says "withdrawn"
    ly = station_header(cv, lang, x0, dx, ry + 34, 14)
    cv.text(sx, y + 2, t["stage"], 14, weight=700, fill=C["muted"], ls=1.2)
    sy = cv.block(sx, y + 24, flat(a["stage_" + lang]), 14, W - sx - 44, 19, max_lines=5)
    # as-of pill + "not confirmed after" under the stage text (right column), not in a band below both columns
    chip(cv, sx, sy + 2, t["asof"].format(d=a["stage_as_of"].isoformat()), C["implemented"], 14, mono=True, rect=True,
         text_col=C["text"])
    sy = cv.block(sx, sy + 40, flat(a["not_confirmed_after_" + lang]), 14, W - sx - 44, 19, fill=C["muted"])
    y = ly + 4   # deadline / other number: under the track (left column), beside the stage column
    lw = sx - 44 - 32
    if not a["wd"]:   # the card's "?" says the same as on the hero, map and timeline keys (visual-review-3 D2)
        y = cv.block(44, y + 22, "? " + t["key"]["q"], 14, lw, 19, fill=C["muted"]) - 19
    if card_deadline(lang, a):
        y = cv.block(44, y + 22, card_deadline(lang, a), 14, lw, 19,
                     weight=700, fill=C["planned"]) - 19
    for x in [y["value"] for y in a.get("inferred_numbers") or []]:
        y = cv.block(44, y + 22, t["alias"].format(x=x), 14, lw, 19, fill=C["muted"]) - 19
    y = max(y, sy - 14)
    h = y + 28   # one frame only: the figure's own rounded card (no inner stroked panel)
    return cv.finish(h, f"{a['number']} — {a['short_' + lang]}", card_desc(lang, a, fam))


def card_mobile(lang, a, fam):
    t = S[lang]
    cv = Canvas(MW, f"app-{a['id']}-mobile.{lang}")
    P = 24
    number(cv, P, 44, a, 18)
    y = card_chips(cv, lang, a, P, 72, MW - P, 12)
    y = cv.block(P, y + 34, fam["name_" + lang], 14, MW - 2 * P, 19)
    x0, dx = P + 20, 70
    ry = y + 20
    track(cv, lang, a, x0, dx, ry, r=6, words=False, qsize=14)
    for i in range(5):
        if not (a["wd"] and i > a["k"]):   # a withdrawn filing has no stations ahead: no number without a mark
            cv.text(x0 + i * dx, ry + 30, str(i + 1), 12, "middle", 700, C["muted"])
    key = " · ".join(f"{i + 1}\u00a0{s}" for i, s in enumerate(t["stations"]))
    if not a["wd"]:
        key += " · ?\u00a0" + t["key"]["q"]   # same meaning of "?" as on every other figure (D2)
    y = cv.block(P, ry + 54, key, 12, MW - 2 * P, 17, fill=C["muted"])
    cv.text(P, y + 10, t["stage"], 12, weight=700, fill=C["muted"], ls=1.2)
    y = cv.block(P, y + 30, flat(a["stage_" + lang]), 13, MW - 2 * P, 18, max_lines=7)
    chip(cv, P, y + 10, t["asof"].format(d=a["stage_as_of"].isoformat()), C["implemented"], 12, mono=True, rect=True,
         text_col=C["text"])
    y = cv.block(P, y + 48, flat(a["not_confirmed_after_" + lang]), 12, MW - 2 * P, 17, fill=C["muted"])
    if card_deadline(lang, a):
        y = cv.block(P, y + 4, card_deadline(lang, a), 12, MW - 2 * P, 17,
                     weight=700, fill=C["planned"])
    for x in [y["value"] for y in a.get("inferred_numbers") or []]:
        y = cv.block(P, y + 4, t["alias"].format(x=x), 12, MW - 2 * P, 17, fill=C["muted"])
    h = y + 6
    return cv.finish(h, f"{a['number']} — {a['short_' + lang]}", card_desc(lang, a, fam))


# ------------------------------------------------------------------ section icons (64x64, no text inside)
# Ported from ASRP_Research_Hub tools/build_visuals.py icons(), with the `verified` green replaced (it reads as
# "granted" here). The research hub's `patent` icon (rosette + ribbons) is deliberately not reused: `filing` is a
# document carrying the filing rail (two stations passed, one not reached).
SW = 'fill="none" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"'


def _frame(stroke):
    return f'<rect x="2" y="2" width="60" height="60" rx="12" fill="{C["panel"]}" stroke="{stroke}" stroke-width="3"/>'


def _page(col):
    return f'<path d="M18 11 H38 L47 20 V53 H18 Z" stroke="{col}" {SW}/><path d="M38 11 V20 H47" stroke="{col}" {SW}/>'


ICON_BODY = {
    "filing": lambda: (_frame(C["accent2"]) + _page(C["accent2"]) +
                       f'<path d="M24 26 H40" stroke="{C["muted"]}" stroke-width="2.4" stroke-linecap="round"/>'
                       f'<path d="M24 40 H41" stroke="{C["muted"]}" stroke-width="2"/>'
                       f'<circle cx="24" cy="40" r="3.4" fill="{C["accent"]}"/>'
                       f'<circle cx="32.5" cy="40" r="3.4" fill="{C["accent"]}"/>'
                       f'<circle cx="41" cy="40" r="3.2" fill="{C["panel"]}" stroke="{C["planned"]}" stroke-width="1.6" '
                       f'stroke-dasharray="2.4 1.8"/>'),
    "disclaimer": lambda: (_frame(C["implemented"]) +
                           f'<path d="M32 13 L52 49 H12 Z" stroke="{C["implemented"]}" {SW}/>'
                           f'<path d="M32 26 V38" stroke="{C["implemented"]}" stroke-width="3.4" stroke-linecap="round"/>'
                           f'<circle cx="32" cy="44" r="2.4" fill="{C["implemented"]}"/>'),
    "copyright": lambda: (_frame(C["accent"]) + _page(C["accent"]) +
                          f'<path d="M37 31 A7 7 0 1 0 37 41" stroke="{C["text"]}" {SW}/>'),
    "overview": lambda: (_frame(C["accent"]) +
                         f'<circle cx="32" cy="32" r="17" stroke="{C["accent"]}" {SW}/>'
                         f'<path d="M32 18 L36 32 L32 46 L28 32 Z" fill="{C["accent2"]}"/>'
                         f'<circle cx="32" cy="32" r="3" fill="{C["text"]}"/>'),
    "structure": lambda: (_frame(C["accent"]) +
                          f'<path d="M14 18 H25 L28 22 H40 V30 H14 Z" stroke="{C["accent"]}" {SW}/>'
                          f'<path d="M20 30 V48 M20 38 H30 M20 48 H30" stroke="{C["muted"]}" {SW}/>'
                          f'<rect x="31" y="34" width="16" height="8" rx="2" stroke="{C["accent"]}" {SW}/>'
                          f'<rect x="31" y="44" width="16" height="8" rx="2" stroke="{C["accent"]}" {SW}/>'),
    "knowledge": lambda: (_frame(C["accent"]) +
                          f'<path d="M14 50 H50" stroke="{C["muted"]}" {SW}/>'
                          f'<rect x="16" y="38" width="6" height="10" rx="1.5" fill="{C["muted"]}"/>'
                          f'<rect x="25" y="32" width="6" height="16" rx="1.5" fill="{C["accent2"]}"/>'
                          f'<rect x="34" y="24" width="6" height="24" rx="1.5" fill="{C["accent"]}"/>'
                          f'<rect x="43" y="16" width="6" height="32" rx="1.5" fill="none" stroke="{C["planned"]}" '
                          f'stroke-width="2" stroke-dasharray="3 2"/>'),
    "ecosystem": lambda: (_frame(C["accent"]) +
                          f'<path d="M32 32 L17 19 M32 32 L47 19 M32 32 L17 45 M32 32 L47 45 M17 19 L47 19 M17 45 L47 45" '
                          f'stroke="{C["muted"]}" stroke-width="2"/>'
                          f'<circle cx="32" cy="32" r="7" fill="{C["accent"]}"/>'
                          f'<circle cx="17" cy="19" r="4.5" fill="{C["accent2"]}"/><circle cx="47" cy="19" r="4.5" fill="{C["accent2"]}"/>'
                          f'<circle cx="17" cy="45" r="4.5" fill="{C["implemented"]}"/><circle cx="47" cy="45" r="4.5" fill="{C["muted"]}"/>'),
    "contact": lambda: (_frame(C["accent"]) +
                        f'<rect x="13" y="19" width="38" height="26" rx="4" stroke="{C["accent"]}" {SW}/>'
                        f'<path d="M14 21 L32 35 L50 21" stroke="{C["accent"]}" {SW}/>'),
}


def icons() -> dict[str, str]:
    return {n: (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64" role="img" '
                f'aria-hidden="true">{b()}</svg>\n') for n, b in ICON_BODY.items()}


# ------------------------------------------------------------------ render, guards, check
def guard(files: dict[Path, str]):
    for p, s in files.items():
        if C["verified"].lower() in s.lower():
            fail(f"{p.name}: uses the banned `verified` green {C['verified']}")
        txt = " ".join(re.findall(r">([^<]+)<", s))
        for pat in BANNED:
            mt = re.search(pat, txt, re.I)
            if mt:
                fail(f"{p.name}: banned phrase / pattern '{mt.group(0)}'")


def render() -> dict[Path, str]:
    apps, fams, asof = model()
    famby = {f["id"]: f for f in fams}
    files: dict[Path, str] = {}
    for lang in LANGS:
        files[OUT / f"hero-banner.{lang}.svg"] = hero(lang, apps, fams, asof)
        files[OUT / f"hero-banner-mobile.{lang}.svg"] = hero_mobile(lang, apps, fams, asof)
        files[OUT / f"portfolio-map.{lang}.svg"] = portfolio(lang, apps, fams, asof)
        files[OUT / f"portfolio-map-mobile.{lang}.svg"] = portfolio_mobile(lang, apps, fams, asof)
        for a in apps:
            files[OUT / f"app-{a['id']}.{lang}.svg"] = card(lang, a, famby[a["family"]])
            files[OUT / f"app-{a['id']}-mobile.{lang}.svg"] = card_mobile(lang, a, famby[a["family"]])
    files.update(visuals_timeline.render(sys.modules[__name__], apps, model_hub()))
    files.update(visuals_linkmap.figures(sys.modules[__name__], apps, fams))   # link-map[-mobile].<lang>.svg
    files.update(visuals_dashboard.render(sys.modules[__name__], apps))   # status-panel[-mobile].<lang>.svg
    for n, s in icons().items():
        files[OUT / "icons" / f"{n}.svg"] = s
    guard(files)
    return files


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="fail if any figure is stale or an extra SVG is present")
    a = ap.parse_args()
    files = render()
    extra = sorted(p for p in OUT.rglob("*.svg") if p not in files) if OUT.exists() else []
    if a.check:
        stale = [p for p, s in files.items() if not p.exists() or p.read_text(encoding="utf-8") != s]
        for p in stale:
            print("stale:", p.relative_to(ROOT))
        for p in extra:
            print("extra:", p.relative_to(ROOT))
        if stale or extra:
            print("run: python3 tools/build_visuals.py")
            return 1
        print(f"figures up to date ({len(files)} files)")
        return 0
    for p, s in files.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(s, encoding="utf-8")
    for p in extra:
        p.unlink()
        print("removed", p.relative_to(ROOT))
    print(f"wrote {len(files)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
