#!/usr/bin/env python3
"""Checks a founder's 08-launch-kit folder. Standard library only.

Usage:
  python3 check_kit.py check <kit_dir> [--type service|product|software|marketplace]
                                       [--hours-per-week N] [--max-share 0.3]
                                       [--sources path/to/sources.json]
  python3 check_kit.py calendar-md <content-calendar.csv> <content-calendar.md>
  python3 check_kit.py --self-test

"check" prints one line per problem and exits 1 if any is an error.
It tests what a machine can test. It does not replace looking at the page
or the critic's rubric.
"""
import csv
import datetime as dt
import json
import os
import re
import sys
import tempfile
from html.parser import HTMLParser

HEADER = ["date", "platform", "format", "hook", "what_to_film_or_write",
          "call_to_action", "goal_metric", "minutes"]
KNOWN_PLATFORMS = {"instagram", "tiktok"}

# Banned wording, built from pieces so this file passes its own check.
_B = [
    r"\bdiv(?:e|es|ing)\s+deep", r"\bdeep\s+dive",
    r"\bunl" + r"ock", r"\blever" + r"ag(?:e|es|ed|ing)\b",
    r"\bgame[- ]?chang" + r"er", r"\bseam" + r"less",
    r"\blet[" + chr(0x2019) + r"']s\s+expl" + r"ore", r"\belev" + r"at(?:e|es|ed|ing)\b",
    r"\bemp" + r"ower",
]
BANNED = [re.compile(p, re.I) for p in _B]
EM_DASH = chr(0x2014)
EMOJI = re.compile("[\U0001F300-\U0001FAFF" + chr(0x2600) + "-" + chr(0x27BF) + chr(0xFE0F) + "]")
CITE = re.compile(r"\[(S\d+)\]")
DATE = re.compile(r"\b20\d\d-\d\d-\d\d\b")
SLOT = re.compile(r"\{\{[^}]+\}\}")


class Report:
    def __init__(self):
        self.items = []

    def err(self, where, msg):
        self.items.append(("ERROR", where, msg))

    def warn(self, where, msg):
        self.items.append(("WARN", where, msg))

    @property
    def errors(self):
        return [i for i in self.items if i[0] == "ERROR"]

    def show(self):
        for level, where, msg in self.items:
            print(f"{level:5} {where}: {msg}")
        print(f"{len(self.errors)} error(s), {len(self.items) - len(self.errors)} warning(s)")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


# ---------- landing page ----------

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = None
        self.h1 = 0
        self.viewport = False
        self.description = False
        self.title = ""
        self.css = ""
        self.text = []
        self.problems = []
        self.cta = []
        self.form_actions = []
        self.label_for = set()
        self.inputs = []          # (id, has_aria, inside_label)
        self._stack = []
        self._in_label = 0
        self._svg_depth = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self._stack.append(tag)
        if tag == "html":
            self.lang = (a.get("lang") or "").strip()
        elif tag == "h1":
            self.h1 += 1
        elif tag == "meta":
            name = (a.get("name") or "").lower()
            if name == "viewport":
                self.viewport = True
            if name == "description" and (a.get("content") or "").strip():
                self.description = True
        elif tag == "script":
            if a.get("src"):
                self.problems.append("outside script: " + a["src"])
        elif tag == "link":
            rel = (a.get("rel") or "").lower()
            href = a.get("href") or ""
            if "stylesheet" in rel or "preconnect" in rel or "font" in href:
                self.problems.append("outside stylesheet or font: " + href)
        elif tag in ("iframe", "embed", "object"):
            self.problems.append(f"<{tag}> loads outside content")
        elif tag in ("img", "video", "audio", "source"):
            src = a.get("src") or ""
            if re.match(r"(?i)^(https?:)?//", src):
                self.problems.append("outside media file: " + src)
            if tag == "img" and "alt" not in a:
                self.problems.append("image without alt text: " + (src or "(no src)"))
        elif tag == "svg":
            if self._svg_depth == 0:
                labelled = a.get("aria-label") or a.get("aria-labelledby")
                hidden = a.get("aria-hidden") == "true"
                if not labelled and not hidden:
                    self.problems.append("svg needs role=\"img\" with aria-label, or aria-hidden=\"true\"")
            self._svg_depth += 1
        elif tag == "label":
            self._in_label += 1
            if a.get("for"):
                self.label_for.add(a["for"])
        elif tag in ("input", "textarea", "select"):
            kind = (a.get("type") or "text").lower()
            if kind not in ("hidden", "submit", "button"):
                self.inputs.append((a.get("id"), bool(a.get("aria-label")), self._in_label > 0, a.get("name")))
        elif tag == "form":
            self.form_actions.append(a.get("action") or "")
        if "data-cta" in a and tag == "a":
            self.cta.append(a.get("href") or "")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag == "label":
            self._in_label = max(0, self._in_label - 1)
        if tag == "svg":
            self._svg_depth = max(0, self._svg_depth - 1)
        if tag in self._stack:
            while self._stack and self._stack.pop() != tag:
                pass

    def handle_data(self, data):
        top = self._stack[-1] if self._stack else ""
        if top == "style":
            self.css += data
        elif top == "title":
            self.title += data
        elif top != "script":
            self.text.append(data)


def check_landing(path, rep):
    where = "landing/index.html"
    if not os.path.isfile(path):
        rep.err(where, "file is missing")
        return
    raw = read(path)
    size_kb = len(raw.encode("utf-8")) / 1024
    if size_kb > 300:
        rep.err(where, f"file is {size_kb:.0f} KB, keep it under 300 KB")
    elif size_kb > 100:
        rep.warn(where, f"file is {size_kb:.0f} KB, aim for under 100 KB")
    no_comments = re.sub(r"(?s)<!--.*?-->", "", raw)
    if SLOT.search(no_comments):
        rep.err(where, "unfilled slot left in the page: " + SLOT.search(no_comments).group(0))
    p = Page()
    p.feed(no_comments)
    if not p.lang:
        rep.err(where, "<html> has no lang attribute")
    if not p.viewport:
        rep.err(where, "no viewport meta tag, the page will not fit a phone")
    if not p.title.strip():
        rep.err(where, "no <title>")
    if not p.description:
        rep.warn(where, "no meta description")
    if p.h1 != 1:
        rep.err(where, f"found {p.h1} h1 headings, there must be exactly one")
    for msg in p.problems:
        rep.err(where, msg)
    if re.search(r"(?i)@import|url\(\s*['\"]?(https?:)?//", p.css):
        rep.err(where, "CSS loads an outside file (@import or url(http...))")
    if ":focus" not in p.css:
        rep.err(where, "no visible focus style in the CSS")
    if re.search(r"\b(transition|animation)\s*:", p.css) and "prefers-reduced-motion" not in p.css:
        rep.err(where, "has motion but no prefers-reduced-motion rule")
    if "@media" not in p.css:
        rep.warn(where, "no @media rule, check the layout at 390 px by eye")
    for ident, aria, wrapped, name in p.inputs:
        if name == "bot-field":
            continue
        if not (aria or wrapped or (ident and ident in p.label_for)):
            rep.err(where, f"form field without a label: {name or ident or '(unnamed)'}")
    targets = set(p.cta)
    if not p.cta:
        rep.err(where, "no call to action marked with data-cta")
    elif len(targets) > 1:
        rep.err(where, "more than one call to action target: " + ", ".join(sorted(targets)))
    outside_forms = {a for a in p.form_actions if re.match(r"(?i)^https?://", a)}
    if len(outside_forms) > 1:
        rep.err(where, "more than one outside form endpoint")
    check_wording(where, " ".join(p.text) + " " + p.title, rep)


# ---------- wording ----------

def check_wording(where, text, rep):
    if EM_DASH in text:
        rep.err(where, "contains an em dash")
    for rx in BANNED:
        m = rx.search(text)
        if m:
            rep.err(where, f"banned wording: \"{m.group(0)}\"")
    if EMOJI.search(text):
        rep.err(where, "contains an emoji")


# ---------- calendar ----------

def load_calendar(path):
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    return rows


def check_calendar(path, rep, hours_per_week=None, max_share=0.3):
    where = "content-calendar.csv"
    if not os.path.isfile(path):
        rep.err(where, "file is missing")
        return
    try:
        rows = load_calendar(path)
    except (csv.Error, UnicodeDecodeError) as e:
        rep.err(where, f"does not parse as CSV: {e}")
        return
    if not rows or [c.strip() for c in rows[0]] != HEADER:
        rep.err(where, "first row must be exactly: " + ",".join(HEADER))
        return
    body = rows[1:]
    if not body:
        rep.err(where, "no rows")
        return
    dates, weeks = [], {}
    for n, row in enumerate(body, start=2):
        if len(row) != len(HEADER):
            rep.err(where, f"row {n} has {len(row)} cells, expected {len(HEADER)}")
            continue
        cell = dict(zip(HEADER, (c.strip() for c in row)))
        empty = [k for k, v in cell.items() if not v]
        if empty:
            rep.err(where, f"row {n} has empty cells: {', '.join(empty)}")
        try:
            d = dt.date.fromisoformat(cell["date"])
        except ValueError:
            rep.err(where, f"row {n} date is not YYYY-MM-DD: {cell['date']}")
            continue
        try:
            minutes = int(cell["minutes"])
            if minutes < 0:
                raise ValueError
        except ValueError:
            rep.err(where, f"row {n} minutes must be a whole number: {cell['minutes']}")
            minutes = 0
        if cell["platform"].lower() not in KNOWN_PLATFORMS:
            rep.warn(where, f"row {n} platform is \"{cell['platform']}\", expected Instagram or TikTok")
        dates.append(d)
        weeks.setdefault(d, 0)
        weeks[d] += minutes
    if not dates:
        return
    if dates != sorted(dates):
        rep.err(where, "rows are not in date order")
    start = min(dates)
    span = (max(dates) - start).days
    if span > 27:
        rep.err(where, f"dates span {span + 1} days, the calendar covers four weeks (28 days)")
    per_week = [0, 0, 0, 0]
    rows_per_week = [0, 0, 0, 0]
    for d in dates:
        w = min((d - start).days // 7, 3)
        rows_per_week[w] += 1
    for d, m in weeks.items():
        per_week[min((d - start).days // 7, 3)] += m
    for i, count in enumerate(rows_per_week, start=1):
        if count == 0:
            rep.err(where, f"week {i} has no rows")
    if hours_per_week:
        cap = hours_per_week * 60 * max_share
        for i, m in enumerate(per_week, start=1):
            if m > cap:
                rep.err(where, f"week {i} needs {m} minutes, more than {max_share:.0%} of the "
                               f"{hours_per_week:g} hours a week the founder has ({cap:.0f} minutes)")
    else:
        rep.warn(where, "no --hours-per-week given, the time budget was not checked")
    with open(path, encoding="utf-8") as f:
        check_wording(where, f.read(), rep)


def calendar_md(csv_path, out_path):
    rows = load_calendar(csv_path)
    if not rows or [c.strip() for c in rows[0]] != HEADER:
        raise SystemExit("first row must be exactly: " + ",".join(HEADER))
    body = [dict(zip(HEADER, (c.strip() for c in r))) for r in rows[1:] if len(r) == len(HEADER)]
    start = min(dt.date.fromisoformat(r["date"]) for r in body)
    out = ["# Content calendar", "",
           "Made from `content-calendar.csv`. Edit the CSV, then make this file again.", ""]
    for w in range(4):
        wk = [r for r in body if min((dt.date.fromisoformat(r["date"]) - start).days // 7, 3) == w]
        if not wk:
            continue
        first = start + dt.timedelta(days=7 * w)
        total = sum(int(r["minutes"]) for r in wk)
        out += [f"## Week {w + 1}: from {first.strftime('%A %d %B %Y')}", "",
                f"About {total // 60} h {total % 60:02d} min of work.", "",
                "| Day | Platform | Format | Hook | What to film or write | Call to action | Goal metric | Min |",
                "|---|---|---|---|---|---|---|---|"]
        for r in wk:
            d = dt.date.fromisoformat(r["date"])
            cells = [d.strftime("%a %d %b"), r["platform"], r["format"], r["hook"],
                     r["what_to_film_or_write"], r["call_to_action"], r["goal_metric"], r["minutes"]]
            out.append("| " + " | ".join(c.replace("|", "/") for c in cells) + " |")
        out.append("")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))


# ---------- documents ----------

def check_doc(kit, name, rep, min_cites=1, ledger=None, need_date=True):
    path = os.path.join(kit, name)
    if not os.path.isfile(path):
        rep.err(name, "file is missing")
        return ""
    text = read(path)
    if SLOT.search(text):
        rep.err(name, "unfilled slot: " + SLOT.search(text).group(0))
    check_wording(name, text, rep)
    cites = set(CITE.findall(text))
    if len(cites) < min_cites:
        rep.err(name, f"cites {len(cites)} source(s), expected at least {min_cites} like [S12]")
    if need_date and not DATE.search(text):
        rep.err(name, "no date (YYYY-MM-DD) found, claims must be dated")
    if ledger is not None:
        for c in sorted(cites - set(ledger)):
            rep.err(name, f"cites [{c}] which is not in the sources ledger")
        for c in sorted(cites & set(ledger)):
            if not ledger[c].get("retrieved"):
                rep.err(name, f"[{c}] has no retrieved date in the ledger")
    return text


NUM = r"(\d[\d,]*(?:\.\d+)?)"
SUM = re.compile(NUM + r"[^\d\n=x\u00d7]{0,30}?\s[x\u00d7]\s*(?:USD\s*)?" + NUM + r"[^\n=]*?=\s*(?:USD\s*)?" + NUM)


def _num(text):
    return float(text.replace(",", ""))


def check_instagram(kit, rep, ledger):
    name = "instagram-analysis.md"
    text = check_doc(kit, name, rep, min_cites=0, ledger=ledger)
    if not text:
        return
    if not re.search(r"\bObserved\b", text):
        rep.err(name, "no line is marked Observed; mark what was seen and where")
    m = re.search(r"(?is)three things to fix first(.*?)(\n## |\Z)", text)
    if not m:
        rep.err(name, "no section \"Three things to fix first\"")
    elif len(re.findall(r"(?m)^\s*[1-9]\.\s+\S", m.group(1))) < 3:
        rep.err(name, "\"Three things to fix first\" needs three numbered items")
    for line in text.splitlines():
        if re.search(r"(?i)password|login code|cookie", line) and not re.search(r"(?i)\bnever\b|\bnot\b|\bno\b", line):
            rep.err(name, "mentions a password, login code or cookie without saying it was never asked for")
            break


def check_content_tools(kit, rep, ledger):
    name = "content-tools.md"
    text = check_doc(kit, name, rep, min_cites=3, ledger=ledger)
    if not text:
        return
    for setup in ("Cheapest", "Balanced", "Best quality"):
        if not re.search(r"(?im)^#+\s*" + setup, text):
            rep.err(name, f"no heading for the \"{setup}\" setup")
    sums = SUM.findall(text)
    if len(sums) < 3:
        rep.err(name, f"shows {len(sums)} sum(s) like \"8 images x USD 0.0336 = USD 0.27\", needs at least one per setup")
    for a, b, c in sums:
        got, said = _num(a) * _num(b), _num(c)
        if abs(got - said) > max(0.01, 0.02 * said):
            rep.err(name, f"sum looks wrong: {a} x {b} is {got:.4g}, not {c}")


def load_ledger(path):
    data = json.loads(read(path))
    items = data["sources"] if isinstance(data, dict) else data
    return {s["id"]: s for s in items}


def check_kit(kit, idea_type=None, hours_per_week=None, max_share=0.3, sources=None):
    rep = Report()
    ledger = None
    if sources:
        try:
            ledger = load_ledger(sources)
        except (OSError, ValueError, KeyError, TypeError) as e:
            rep.err("sources", f"cannot read the ledger: {e}")
    check_landing(os.path.join(kit, "landing", "index.html"), rep)
    check_calendar(os.path.join(kit, "content-calendar.csv"), rep, hours_per_week, max_share)
    if not os.path.isfile(os.path.join(kit, "content-calendar.md")):
        rep.err("content-calendar.md", "file is missing (make it with the calendar-md command)")
    check_instagram(kit, rep, ledger)
    check_doc(kit, "social-plan.md", rep, min_cites=5, ledger=ledger)
    check_content_tools(kit, rep, ledger)
    check_doc(kit, "tools.md", rep, min_cites=3, ledger=ledger)
    if idea_type in ("product", "marketplace"):
        check_doc(kit, "fulfilment.md", rep, min_cites=3, ledger=ledger)
    if idea_type in ("service", "marketplace"):
        check_doc(kit, os.path.join("chatbot", "README.md"), rep, min_cites=2, ledger=ledger)
        check_doc(kit, os.path.join("chatbot", "knowledge.md"), rep, min_cites=0, need_date=True)
        check_doc(kit, os.path.join("chatbot", "system-prompt.md"), rep, min_cites=0, need_date=False)
        tests = check_doc(kit, os.path.join("chatbot", "test-conversations.md"), rep, min_cites=0, need_date=False)
        if tests:
            heads = re.findall(r"(?m)^## +(\d+)\.(.*)$", tests)
            if len(heads) < 10:
                rep.err("chatbot/test-conversations.md", f"has {len(heads)} conversations, needs 10")
            handoffs = len(re.findall(r"(?i)must hand to a person", tests))
            if handoffs < 2:
                rep.err("chatbot/test-conversations.md",
                        f"{handoffs} conversation(s) marked \"Must hand to a person\", needs at least 2")
    if not (os.path.isfile(os.path.join(kit, "higgsfield-prompts.md"))
            or os.path.isdir(os.path.join(kit, "media"))):
        rep.warn("higgsfield-prompts.md", "no shot list and no media folder")
    return rep


# ---------- self test ----------

GOOD_PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Test</title>
<meta name="description" content="A test page.">
<style>a:focus-visible{outline:2px solid}.b{transition:transform .1s}
@media (prefers-reduced-motion: reduce){*{transition:none}}@media (min-width:40rem){p{margin:0}}</style>
</head><body><h1>One promise</h1><a data-cta href="https://wa.me/1">Message us</a>
<svg role="img" aria-label="A cup"><circle r="4"/></svg>
<a data-cta href="https://wa.me/1">Message us</a></body></html>"""


IG_OK = """Written 2026-12-01. We never asked for your password.
| Bio | Says nothing about who it is for | Observed | public page, 2026-12-01 |
## 3. Three things to fix first
1. Rewrite the bio.
2. Fix the link.
3. Post one reel a week.
"""

TOOLS_OK = """Checked 2026-12-01. Prices [S1] [S2] [S3].
### Cheapest
- 8 images x USD 0.0336 = USD 0.27
### Balanced
- 8 images x USD 0.134 = USD 1.07
### Best quality
- 40 seconds x USD 0.157 a second = USD 6.28
"""


def _write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def _make_kit(root):
    _write(os.path.join(root, "landing", "index.html"), GOOD_PAGE)
    start = dt.date(2026, 12, 7)
    lines = [",".join(HEADER)]
    for i in range(0, 28, 2):
        d = start + dt.timedelta(days=i)
        lines.append(f"{d.isoformat()},Instagram,Reel,\"A hook, with a comma\",Film it,Message us,Shares,60")
    _write(os.path.join(root, "content-calendar.csv"), "\n".join(lines) + "\n")
    calendar_md(os.path.join(root, "content-calendar.csv"), os.path.join(root, "content-calendar.md"))
    cited = "Checked 2026-12-01. " + " ".join(f"Claim [S{i}]." for i in range(1, 7))
    _write(os.path.join(root, "social-plan.md"), cited)
    _write(os.path.join(root, "tools.md"), cited)
    _write(os.path.join(root, "instagram-analysis.md"), IG_OK)
    _write(os.path.join(root, "content-tools.md"), TOOLS_OK)
    _write(os.path.join(root, "chatbot", "README.md"), cited)
    _write(os.path.join(root, "chatbot", "knowledge.md"), "Updated 2026-12-01.")
    _write(os.path.join(root, "chatbot", "system-prompt.md"), "Prompt.")
    tests = "\n".join(f"## {i}. Test\n" + ("**Must hand to a person.**\n" if i > 8 else "") for i in range(1, 11))
    _write(os.path.join(root, "chatbot", "test-conversations.md"), tests)
    _write(os.path.join(root, "higgsfield-prompts.md"), "Shots.")
    _write(os.path.join(root, "sources.json"), json.dumps(
        {"sources": [{"id": f"S{i}", "retrieved": "2026-12-01"} for i in range(1, 7)]}))


def self_test():
    with tempfile.TemporaryDirectory() as root:
        _make_kit(root)
        src = os.path.join(root, "sources.json")
        rep = check_kit(root, "service", hours_per_week=40, sources=src)
        assert not rep.errors, rep.items

        def expect(fragment, **kw):
            r = check_kit(root, "service", hours_per_week=kw.get("hours", 40), sources=src)
            assert any(fragment in m for _, _, m in r.errors), (fragment, r.items)

        page = os.path.join(root, "landing", "index.html")
        _write(page, GOOD_PAGE.replace("<h1>One promise</h1>", "<h1>A</h1><h1>B</h1>"))
        expect("h1 headings")
        _write(page, GOOD_PAGE.replace('href="https://wa.me/1">Message us</a></body>', 'href="#form">Sign up</a></body>'))
        expect("more than one call to action")
        _write(page, GOOD_PAGE.replace("<h1>", '<script src="https://x.example/a.js"></script><h1>'))
        expect("outside script")
        _write(page, GOOD_PAGE.replace("One promise", "One promise " + EM_DASH + " really"))
        expect("em dash")
        _write(page, GOOD_PAGE.replace("One promise", "A seam" + "less promise"))
        expect("banned wording")
        _write(page, GOOD_PAGE.replace("One promise", "{{PROMISE}}"))
        expect("unfilled slot")
        _write(page, GOOD_PAGE)
        expect("more than 30%", hours=2)
        plan = os.path.join(root, "social-plan.md")
        _write(plan, "Checked 2026-12-01. " + " ".join(f"Claim [S{i}]." for i in range(1, 6)) + " New [S99].")
        expect("not in the sources ledger")
        _write(plan, "Claim [S1].")
        expect("expected at least 5")
        cal = os.path.join(root, "content-calendar.csv")
        _write(cal, ",".join(HEADER) + "\n2026-12-07,Instagram,Reel,Hook,Film,,Shares,60\n")
        expect("empty cells")
        _write(cal, "\n".join([",".join(HEADER)] + [
            f"{(dt.date(2026, 12, 7) + dt.timedelta(days=i)).isoformat()},Instagram,Reel,Hook,Film,Message us,Shares,60"
            for i in range(0, 28, 2)]) + "\n")
        ig = os.path.join(root, "instagram-analysis.md")
        _write(ig, IG_OK.replace("Observed", "Seen"))
        expect("marked Observed")
        _write(ig, IG_OK.replace("3. Post one reel a week.\n", ""))
        expect("three numbered items")
        _write(ig, IG_OK + "Send your password so we can look.\n")
        expect("password")
        _write(ig, IG_OK)
        ct = os.path.join(root, "content-tools.md")
        _write(ct, TOOLS_OK.replace("= USD 0.27", "= USD 2.70"))
        expect("sum looks wrong")
        _write(ct, TOOLS_OK.replace("### Balanced", "### Middle"))
        expect("Balanced")
        _write(ct, TOOLS_OK.replace("8 images x USD 0.134 = USD 1.07", "About a dollar"))
        expect("needs at least one per setup")
        _write(ct, TOOLS_OK)
        _write(plan, "Checked 2026-12-01. " + " ".join(f"Claim [S{i}]." for i in range(1, 7)))
        rep = check_kit(root, "service", hours_per_week=40, sources=src)
        assert not rep.errors, rep.items
    print("self-test passed")


def main(argv):
    if "--self-test" in argv:
        self_test()
        return 0
    if len(argv) >= 3 and argv[0] == "calendar-md":
        calendar_md(argv[1], argv[2])
        print("wrote " + argv[2])
        return 0
    if len(argv) >= 2 and argv[0] == "check":
        kit = argv[1]
        opts = {"--type": None, "--hours-per-week": None, "--max-share": "0.3", "--sources": None}
        rest = argv[2:]
        for i in range(0, len(rest) - 1, 2):
            if rest[i] in opts:
                opts[rest[i]] = rest[i + 1]
        hours = float(opts["--hours-per-week"]) if opts["--hours-per-week"] else None
        rep = check_kit(kit, opts["--type"], hours, float(opts["--max-share"]), opts["--sources"])
        rep.show()
        return 1 if rep.errors else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
