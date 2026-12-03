#!/usr/bin/env python3
"""Build the investor deck: deck.json -> one self-contained deck.html.

The deck engine lives in assets/deck-template.html. This script checks a
founder's deck.json against the schema in references/deck-schema.md, embeds
local images as data URIs, puts the slides into the template and writes one
HTML file that opens offline in any browser.

Standard library only. Python 3.8 or newer.

Usage:
  build_deck.py deck.json                     check, then write deck.html next to it
  build_deck.py deck.json -o out.html         choose the output path
  build_deck.py deck.json --check             check only, write nothing
  build_deck.py deck.json --ledger sources.json   also check [S12] citations
  build_deck.py deck.json --list-numbers      print every figure with its source
  build_deck.py deck.json --numbers numbers.md --report build-report.txt
                                              save the figures list and this run's output
  build_deck.py deck.json --check-render      look for overflow in a headless browser
  build_deck.py deck.json --shots DIR         save one PNG per slide (final step)
  build_deck.py deck.json --pdf deck.pdf      print the deck to a PDF, one slide per page
  build_deck.py --self-test

Exit code 0 means the deck was written (or is valid). 1 means errors.
"""

import argparse
import base64
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

SCHEMA_VERSION = 1
MAX_SLIDES = 14
MIN_SLIDES = 5
TARGET_WORDS = 15          # the house target for one slide
SPEAKING_WPM = 150
TARGET_MINUTES = 3.0
MAX_IMAGE_BYTES = 4 * 1024 * 1024
WARN_IMAGE_BYTES = 1024 * 1024

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "assets", "deck-template.html")
SAMPLE = os.path.join(HERE, "..", "assets", "sample-deck.json")

DATA_RE = re.compile(r'(<script id="deck-data" type="application/json">)(.*?)(</script>)', re.S)
CITE_RE = re.compile(r"\[(S[1-9][0-9]*)\]")
PENDING_RE = re.compile(r"\[(N[1-9][0-9]*)\]")
YEAR_RE = re.compile(r"\b(?:19|20)\d\d\b")
EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]")
HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
WORD_RE = re.compile(r"[^\W\d_]")  # a token counts as a word if it has a letter
BANNED = ["dive deep", "deep dive", "unlock", "game-changer", "game changer", "seamless",
          "elevate", "empower", "leverage", "revolutionary", "disrupt", "synergy",
          "world-class", "best-in-class", "cutting-edge"]
IMAGE_TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
               ".webp": "image/webp", ".gif": "image/gif", ".svg": "image/svg+xml"}

COMMON = {"type", "id", "notes", "source", "build"}
HEAD = {"kicker", "headline"}

# For each slide type: required keys, optional keys, whether a source line is
# always required (the slide exists to show a number), whether a headline is
# required, and the largest number of words allowed on screen.
TYPES = {
    "title":          dict(req=[], opt=["company", "tagline", "kicker", "presenter", "date", "image", "alt"], numeric=False, words=18),
    "statement":      dict(req=["text"], opt=["kicker", "sub", "size"], numeric=False, words=22),
    "problem":        dict(req=["points"], opt=list(HEAD), numeric=False, words=40),
    "solution":       dict(req=["points"], opt=list(HEAD), numeric=False, words=40),
    "agenda":         dict(req=["items"], opt=list(HEAD) + ["current", "step_through"], numeric=False, words=26),
    "stat":           dict(req=["value", "label"], opt=list(HEAD) + ["from"], numeric=True, words=26),
    "bars":           dict(req=["rows", "headline"], opt=["kicker", "max", "y_prefix", "y_suffix"], numeric=True, words=30),
    "line-chart":     dict(req=["x", "series", "headline"], opt=["kicker", "y_prefix", "y_suffix", "y_max", "marker"], numeric=True, words=22),
    "bar-chart":      dict(req=["bars", "headline"], opt=["kicker", "y_prefix", "y_suffix", "y_max"], numeric=True, words=16),
    "timeline":       dict(req=["items"], opt=list(HEAD), numeric=False, words=30),
    "strike-list":    dict(req=["items"], opt=list(HEAD) + ["after"], numeric=False, words=26),
    "comparison":     dict(req=["columns", "rows", "headline"], opt=["kicker"], numeric=False, words=40),
    "market":         dict(req=["tam", "sam", "som"], opt=list(HEAD), numeric=True, words=44),
    "business-model": dict(req=["parts"], opt=list(HEAD) + ["operators", "facts"], numeric=True, words=32),
    "team":           dict(req=["members"], opt=list(HEAD) + ["facts"], numeric=False, words=70),
    "use-of-funds":   dict(req=["items"], opt=list(HEAD) + ["total", "style", "milestone", "y_prefix", "y_suffix"], numeric=True, words=32),
    "ask":            dict(req=["amount"], opt=["kicker", "terms", "milestones", "milestones_title"], numeric=True, words=34),
    "image":          dict(req=["src", "alt"], opt=list(HEAD) + ["caption", "fit"], numeric=False, words=24),
    "closing":        dict(req=[], opt=["company", "line", "contact", "ask", "kicker"], numeric=False, words=18),
}
# Types where a figure in the text does not need a source line: dates, contact
# details, and founder biographies (the fact-checker checks those against intake).
NO_DIGIT_RULE = {"title", "closing", "team"}
SINGLE_IDEA = {"title", "statement", "stat", "closing"}
TOP_KEYS = {"schema_version", "company", "tagline", "accent", "lang", "footer", "illustrative", "slides"}


class Report:
    def __init__(self):
        self.errors, self.warnings = [], []

    def err(self, where, msg):
        self.errors.append("%s: %s" % (where, msg))

    def warn(self, where, msg):
        self.warnings.append("%s: %s" % (where, msg))


# ----------------------------------------------------------------- helpers

def is_str(v):
    return isinstance(v, str) and v.strip() != ""


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v == v and abs(v) != float("inf")


def strip_marks(text):
    """Remove the inline marks: *accent*, _underline_, {circled}."""
    text = re.sub(r"\*([^*\n]+)\*", r"\1", text)
    text = re.sub(r"\b_([^_\n]+)_", r"\1", text)
    return re.sub(r"\{([^}\n]+)\}", r"\1", text)


def count_words(texts):
    n = 0
    for t in texts:
        for tok in strip_marks(str(t)).split():
            if WORD_RE.search(tok):
                n += 1
    return n


def has_figure(text):
    """True if the text shows a number that is not just a year."""
    return bool(re.search(r"\d", YEAR_RE.sub("", str(text))))


AMOUNT_RE = re.compile(r"(\d[\d,]*(?:\.\d+)?)\s*(k|m|bn|b|thousand|million|billion)?(?![a-z])", re.I)
SCALE = {"k": 1e3, "thousand": 1e3, "m": 1e6, "million": 1e6, "b": 1e9, "bn": 1e9, "billion": 1e9}


def amounts(text):
    """Numbers written in a text, with k, M and B read as thousands, millions and billions."""
    out = []
    for m in AMOUNT_RE.finditer(str(text)):
        try:
            out.append(float(m.group(1).replace(",", "")) * SCALE.get((m.group(2) or "").lower(), 1))
        except ValueError:
            pass
    return out


def close(a, b, tol=0.01):
    return abs(a - b) <= tol * max(abs(a), abs(b), 1e-9)


def contrast(hex_a, hex_b):
    def lum(hx):
        vals = []
        for i in (1, 3, 5):
            c = int(hx[i:i + 2], 16) / 255.0
            vals.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
        return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]
    a, b = lum(hex_a), lum(hex_b)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def visible_texts(s):
    """(texts that count as words on screen, texts checked for figures, all strings on screen)."""
    t = s.get("type")
    words, figures = [], []

    def w(*vals):
        for v in vals:
            if isinstance(v, str):
                words.append(v)
                figures.append(v)

    def w_only(*vals):  # shown, but dates and labels: no source needed for their digits
        for v in vals:
            if isinstance(v, str):
                words.append(v)

    w_only(s.get("kicker"))
    w(s.get("headline"))
    if t == "title":
        w(s.get("tagline")); w_only(s.get("presenter"), s.get("date"), s.get("company"))
    elif t == "statement":
        w(s.get("text"), s.get("sub"))
    elif t in ("problem", "solution"):
        for p in s.get("points") or []:
            if isinstance(p, str):
                w(p)
            elif isinstance(p, dict):
                w(p.get("title"), p.get("text"))
    elif t == "agenda":
        w(*[i for i in s.get("items") or [] if isinstance(i, str)])
    elif t == "stat":
        w(s.get("value"), s.get("from"), s.get("label"))
    elif t == "bars":
        for r in s.get("rows") or []:
            if isinstance(r, dict):
                w(r.get("label"), r.get("display"))
    elif t == "line-chart":
        for se in s.get("series") or []:
            if isinstance(se, dict):
                w(se.get("name"), se.get("display"))
        if isinstance(s.get("marker"), dict):
            w(s["marker"].get("text"))
    elif t == "bar-chart":
        for b in s.get("bars") or []:
            if isinstance(b, dict):
                figures.append(str(b.get("display", "")))
    elif t == "timeline":
        # Only one card is on screen at a time: count the longest one.
        best = []
        for it in s.get("items") or []:
            if isinstance(it, dict):
                card = [x for x in (it.get("kicker"), it.get("title"), it.get("text")) if isinstance(x, str)]
                figures.extend(x for x in (it.get("title"), it.get("text")) if isinstance(x, str))
                if count_words(card) > count_words(best):
                    best = card
        words.extend(best)
    elif t == "strike-list":
        w(*[i for i in s.get("items") or [] if isinstance(i, str)]); w(s.get("after"))
    elif t == "comparison":
        w(*[c for c in s.get("columns") or [] if isinstance(c, str)])
        for r in s.get("rows") or []:
            if isinstance(r, dict):
                w(r.get("label")); w(*[v for v in r.get("values") or [] if isinstance(v, str)])
    elif t == "market":
        for k in ("tam", "sam", "som"):
            m = s.get(k)
            if isinstance(m, dict):
                w(m.get("value"), m.get("label"), m.get("math"))
    elif t == "business-model":
        for p in s.get("parts") or []:
            if isinstance(p, dict):
                w(p.get("value"), p.get("label"))
        w(s.get("facts"))
    elif t == "team":
        for m in s.get("members") or []:
            if isinstance(m, dict):
                w(m.get("name"), m.get("role"), m.get("why"))
        w(s.get("facts"))
    elif t == "use-of-funds":
        w(s.get("total"), s.get("milestone"))
        for it in s.get("items") or []:
            if isinstance(it, dict):
                w(it.get("label"), it.get("display"))
    elif t == "ask":
        w(s.get("amount"), s.get("terms"), s.get("milestones_title"))
        w(*[m for m in s.get("milestones") or [] if isinstance(m, str)])
    elif t == "image":
        w(s.get("caption"))
    elif t == "closing":
        w(s.get("line")); w_only(s.get("contact"), s.get("ask"), s.get("company"))
    return words, figures


def all_strings(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, list):
        for v in node:
            for x in all_strings(v):
                yield x
    elif isinstance(node, dict):
        for k, v in node.items():
            if k in ("image", "src"):
                continue
            for x in all_strings(v):
                yield x


# -------------------------------------------------------------- validation

def check_len(rep, where, name, value, limit):
    if isinstance(value, str) and len(strip_marks(value)) > limit:
        rep.err(where, "`%s` is %d characters; the limit is %d so it fits the slide. Shorten it and move the detail to `notes`."
                % (name, len(strip_marks(value)), limit))


def check_list(rep, where, name, value, lo, hi):
    if not isinstance(value, list):
        rep.err(where, "`%s` must be a list." % name)
        return False
    if not (lo <= len(value) <= hi):
        rep.err(where, "`%s` has %d items; it needs %d to %d." % (name, len(value), lo, hi))
        return False
    return True


def check_type_fields(rep, where, s):
    t = s["type"]
    g = s.get
    check_len(rep, where, "kicker", g("kicker"), 44)
    check_len(rep, where, "headline", g("headline"), 72)
    if t == "title":
        check_len(rep, where, "tagline", g("tagline"), 90)
        check_len(rep, where, "presenter", g("presenter"), 60)
        if g("image") and not is_str(g("alt")):
            rep.err(where, "an `image` needs `alt`: one line that says what the picture shows.")
    elif t == "statement":
        check_len(rep, where, "text", g("text"), 140)
        check_len(rep, where, "sub", g("sub"), 110)
        if "size" in s and not (is_num(g("size")) and 48 <= g("size") <= 160):
            rep.err(where, "`size` must be a number from 48 to 160.")
    elif t in ("problem", "solution"):
        if check_list(rep, where, "points", g("points"), 1, 3):
            for i, p in enumerate(g("points")):
                if isinstance(p, str):
                    check_len(rep, where, "points[%d]" % i, p, 64)
                elif isinstance(p, dict) and is_str(p.get("title")):
                    extra = set(p) - {"title", "text"}
                    if extra:
                        rep.err(where, "points[%d] has unknown keys: %s." % (i, ", ".join(sorted(extra))))
                    check_len(rep, where, "points[%d].title" % i, p.get("title"), 64)
                    check_len(rep, where, "points[%d].text" % i, p.get("text"), 110)
                else:
                    rep.err(where, "points[%d] must be a string or an object with `title` (and optional `text`)." % i)
    elif t == "agenda":
        if check_list(rep, where, "items", g("items"), 2, 5):
            for i, it in enumerate(g("items")):
                if not is_str(it):
                    rep.err(where, "items[%d] must be text." % i)
                check_len(rep, where, "items[%d]" % i, it, 40)
            if "current" in s and not (isinstance(g("current"), int) and 0 <= g("current") < len(g("items"))):
                rep.err(where, "`current` must be the position of an item, starting at 0.")
    elif t == "stat":
        if not is_str(g("value")) or not re.search(r"\d", str(g("value"))):
            rep.err(where, "`value` must be text with a number in it, for example \"$4,200\" or \"38%\".")
        check_len(rep, where, "value", g("value"), 10)
        check_len(rep, where, "label", g("label"), 110)
        if "from" in s:
            a, b = str(g("from")), str(g("value"))
            if len(a) != len(b) or any(x.isdigit() != y.isdigit() for x, y in zip(a, b)):
                rep.err(where, "`from` must have the same shape as `value` (same length, digits in the same places), for example \"$0,900\" to \"$4,200\".")
    elif t == "bars":
        if check_list(rep, where, "rows", g("rows"), 2, 5):
            for i, r in enumerate(g("rows")):
                if not (isinstance(r, dict) and is_str(r.get("label")) and is_num(r.get("value")) and r.get("value") >= 0):
                    rep.err(where, "rows[%d] needs `label` (text) and `value` (a number, zero or more)." % i)
                    continue
                extra = set(r) - {"label", "value", "display", "accent"}
                if extra:
                    rep.err(where, "rows[%d] has unknown keys: %s." % (i, ", ".join(sorted(extra))))
                check_len(rep, where, "rows[%d].label" % i, r.get("label"), 44)
                check_len(rep, where, "rows[%d].display" % i, r.get("display"), 14)
    elif t == "line-chart":
        xs = g("x")
        ok = check_list(rep, where, "x", xs, 2, 24)
        if ok:
            for i, x in enumerate(xs):
                if not is_str(x):
                    rep.err(where, "x[%d] must be text (a label such as \"Jan\")." % i)
                check_len(rep, where, "x[%d]" % i, x, 10)
        if check_list(rep, where, "series", g("series"), 1, 3):
            for i, se in enumerate(g("series")):
                if not (isinstance(se, dict) and is_str(se.get("name")) and isinstance(se.get("values"), list)):
                    rep.err(where, "series[%d] needs `name` and `values`." % i)
                    continue
                extra = set(se) - {"name", "values", "forecast", "accent", "display"}
                if extra:
                    rep.err(where, "series[%d] has unknown keys: %s." % (i, ", ".join(sorted(extra))))
                check_len(rep, where, "series[%d].name" % i, se.get("name"), 16)
                vals = se["values"]
                if ok and len(vals) != len(xs):
                    rep.err(where, "series[%d] has %d values but `x` has %d labels. Use null where there is no value." % (i, len(vals), len(xs)))
                if any(v is not None and not is_num(v) for v in vals):
                    rep.err(where, "series[%d].values must be numbers or null." % i)
                elif sum(1 for v in vals if v is not None) < 2:
                    rep.err(where, "series[%d] needs at least two numbers to draw a line." % i)
                elif any(v is not None and v < 0 for v in vals):
                    rep.err(where, "series[%d] has a negative value; this chart starts at zero. Use a `bars` or `stat` slide." % i)
        m = g("marker")
        if m is not None and not (isinstance(m, dict) and is_str(m.get("x")) and is_str(m.get("text")) and isinstance(xs, list) and m.get("x") in xs):
            rep.err(where, "`marker` needs `x` (one of the x labels) and `text`.")
        elif isinstance(m, dict):
            check_len(rep, where, "marker.text", m.get("text"), 30)
    elif t == "bar-chart":
        if check_list(rep, where, "bars", g("bars"), 2, 8):
            for i, b in enumerate(g("bars")):
                if not (isinstance(b, dict) and is_str(b.get("label")) and is_num(b.get("value")) and b.get("value") >= 0):
                    rep.err(where, "bars[%d] needs `label` (text) and `value` (a number, zero or more)." % i)
                    continue
                extra = set(b) - {"label", "value", "display", "forecast"}
                if extra:
                    rep.err(where, "bars[%d] has unknown keys: %s." % (i, ", ".join(sorted(extra))))
                check_len(rep, where, "bars[%d].label" % i, b.get("label"), 12)
                check_len(rep, where, "bars[%d].display" % i, b.get("display"), 9)
    elif t == "timeline":
        if check_list(rep, where, "items", g("items"), 2, 5):
            for i, it in enumerate(g("items")):
                if not (isinstance(it, dict) and is_str(it.get("label")) and is_str(it.get("title"))):
                    rep.err(where, "items[%d] needs `label` (the date under the line) and `title`." % i)
                    continue
                extra = set(it) - {"label", "title", "text", "kicker"}
                if extra:
                    rep.err(where, "items[%d] has unknown keys: %s." % (i, ", ".join(sorted(extra))))
                check_len(rep, where, "items[%d].label" % i, it.get("label"), 14)
                check_len(rep, where, "items[%d].title" % i, it.get("title"), 56)
                check_len(rep, where, "items[%d].text" % i, it.get("text"), 100)
    elif t == "strike-list":
        if check_list(rep, where, "items", g("items"), 2, 4):
            for i, it in enumerate(g("items")):
                if not is_str(it):
                    rep.err(where, "items[%d] must be text." % i)
                check_len(rep, where, "items[%d]" % i, it, 38)
        check_len(rep, where, "after", g("after"), 60)
    elif t == "comparison":
        cols = g("columns")
        okc = check_list(rep, where, "columns", cols, 2, 4)
        if okc:
            for i, c in enumerate(cols):
                if not is_str(c):
                    rep.err(where, "columns[%d] must be text. The first column is you." % i)
                check_len(rep, where, "columns[%d]" % i, c, 20)
        if check_list(rep, where, "rows", g("rows"), 2, 5):
            for i, r in enumerate(g("rows")):
                if not (isinstance(r, dict) and is_str(r.get("label")) and isinstance(r.get("values"), list)):
                    rep.err(where, "rows[%d] needs `label` and `values`." % i)
                    continue
                check_len(rep, where, "rows[%d].label" % i, r.get("label"), 32)
                if okc and len(r["values"]) != len(cols):
                    rep.err(where, "rows[%d] has %d values but there are %d columns." % (i, len(r["values"]), len(cols)))
                for j, v in enumerate(r["values"]):
                    if not (isinstance(v, bool) or is_str(v)):
                        rep.err(where, "rows[%d].values[%d] must be true, false or short text." % (i, j))
                    check_len(rep, where, "rows[%d].values[%d]" % (i, j), v, 16)
    elif t == "market":
        for k in ("tam", "sam", "som"):
            m = g(k)
            if not (isinstance(m, dict) and is_str(m.get("value")) and is_str(m.get("label")) and is_str(m.get("math"))):
                rep.err(where, "`%s` needs `value` (for example \"$48M\"), `label` (who that is, in plain words) and `math` (the bottom-up sum that gives the value)." % k)
                continue
            extra = set(m) - {"value", "label", "math"}
            if extra:
                rep.err(where, "`%s` has unknown keys: %s." % (k, ", ".join(sorted(extra))))
            check_len(rep, where, k + ".value", m.get("value"), 8)
            check_len(rep, where, k + ".label", m.get("label"), 46)
            check_len(rep, where, k + ".math", m.get("math"), 64)
            val, parts = amounts(m.get("value")), amounts(m.get("math"))
            if len(val) == 1 and len(parts) == 2 and re.search(r"[×x*]", m["math"]) and "%" not in m["math"]:
                if not close(parts[0] * parts[1], val[0], 0.02):
                    rep.err(where, "`%s.math` does not give `%s.value`: %s is %s, not %s. Fix the sum or the value."
                            % (k, k, m["math"], "{:,.0f}".format(parts[0] * parts[1]), m["value"]))
        sizes = [amounts(g(k).get("value")) if isinstance(g(k), dict) else [] for k in ("tam", "sam", "som")]
        if all(len(x) == 1 for x in sizes) and not (sizes[0][0] >= sizes[1][0] >= sizes[2][0]):
            rep.err(where, "the market sizes must shrink: `tam` is the whole market, `sam` the part you can reach, `som` the part you can win.")
    elif t == "business-model":
        if check_list(rep, where, "parts", g("parts"), 2, 4):
            for i, p in enumerate(g("parts")):
                if not (isinstance(p, dict) and is_str(p.get("value")) and is_str(p.get("label"))):
                    rep.err(where, "parts[%d] needs `value` and `label`." % i)
                    continue
                check_len(rep, where, "parts[%d].value" % i, p.get("value"), 9)
                check_len(rep, where, "parts[%d].label" % i, p.get("label"), 44)
            vals = [amounts(p.get("value")) if isinstance(p, dict) else [] for p in g("parts")]
            texts = " ".join(str(p.get("value")) for p in g("parts") if isinstance(p, dict))
            if g("operators") is None and len(vals) >= 3 and all(len(v) == 1 for v in vals) and "%" not in texts:
                product = 1.0
                for v in vals[:-1]:
                    product *= v[0]
                if not close(product, vals[-1][0], 0.02):
                    rep.err(where, "the parts do not multiply to the last one: the product is %s, the slide says %s. Fix the numbers, or set `operators` if the sum is not a product."
                            % ("{:,.0f}".format(product), g("parts")[-1].get("value")))
            ops = g("operators")
            if ops is not None and not (isinstance(ops, list) and len(ops) == len(g("parts")) - 1 and all(is_str(o) and len(o) <= 2 for o in ops)):
                rep.err(where, "`operators` must list one short sign between each pair of parts, for example [\"×\", \"=\"].")
        check_len(rep, where, "facts", g("facts"), 70)
    elif t == "team":
        if check_list(rep, where, "members", g("members"), 1, 4):
            for i, m in enumerate(g("members")):
                if not (isinstance(m, dict) and is_str(m.get("name"))):
                    rep.err(where, "members[%d] needs `name`." % i)
                    continue
                extra = set(m) - {"name", "role", "why", "image", "alt"}
                if extra:
                    rep.err(where, "members[%d] has unknown keys: %s." % (i, ", ".join(sorted(extra))))
                check_len(rep, where, "members[%d].name" % i, m.get("name"), 28)
                check_len(rep, where, "members[%d].role" % i, m.get("role"), 30)
                check_len(rep, where, "members[%d].why" % i, m.get("why"), 100 if len(g("members")) <= 3 else 70)
        check_len(rep, where, "facts", g("facts"), 90)
    elif t == "use-of-funds":
        if check_list(rep, where, "items", g("items"), 2, 5):
            for i, it in enumerate(g("items")):
                if not (isinstance(it, dict) and is_str(it.get("label")) and is_num(it.get("amount")) and it.get("amount") > 0):
                    rep.err(where, "items[%d] needs `label` and `amount` (a number above zero)." % i)
                    continue
                extra = set(it) - {"label", "amount", "display"}
                if extra:
                    rep.err(where, "items[%d] has unknown keys: %s." % (i, ", ".join(sorted(extra))))
                check_len(rep, where, "items[%d].label" % i, it.get("label"), 30)
                check_len(rep, where, "items[%d].display" % i, it.get("display"), 10)
        if g("style") not in (None, "split", "bars"):
            rep.err(where, "`style` must be \"split\" or \"bars\".")
        elif g("style") == "bars" and isinstance(g("items"), list) and len(g("items")) > 4:
            rep.err(where, "the \"bars\" style fits 4 items at most. Merge two, or use the \"split\" style.")
        check_len(rep, where, "total", g("total"), 12)
        check_len(rep, where, "milestone", g("milestone"), 70)
        tot = amounts(g("total")) if g("total") else []
        if len(tot) == 1 and isinstance(g("items"), list) and all(isinstance(it, dict) and is_num(it.get("amount")) for it in g("items")):
            added = sum(it["amount"] for it in g("items"))
            if not close(added, tot[0], 0.005):
                rep.err(where, "the items add up to %s but `total` says %s. They must match." % ("{:,.0f}".format(added), g("total")))
    elif t == "ask":
        if not is_str(g("amount")) or not re.search(r"\d", str(g("amount"))):
            rep.err(where, "`amount` must be text with a number in it, for example \"$150,000\".")
        check_len(rep, where, "amount", g("amount"), 11)
        check_len(rep, where, "terms", g("terms"), 64)
        if "milestones" in s and check_list(rep, where, "milestones", g("milestones"), 1, 4):
            for i, m in enumerate(g("milestones")):
                if not is_str(m):
                    rep.err(where, "milestones[%d] must be text." % i)
                check_len(rep, where, "milestones[%d]" % i, m, 48)
    elif t == "image":
        check_len(rep, where, "caption", g("caption"), 110)
        if g("fit") not in (None, "cover", "contain"):
            rep.err(where, "`fit` must be \"cover\" or \"contain\".")
    elif t == "closing":
        check_len(rep, where, "line", g("line"), 90)
        check_len(rep, where, "contact", g("contact"), 64)
        check_len(rep, where, "ask", g("ask"), 44)


def validate(deck, ledger_ids=None):
    """Return (Report, per-slide stats). Never raises on bad input."""
    rep, stats = Report(), []
    if not isinstance(deck, dict):
        rep.err("deck", "deck.json must be an object with `company` and `slides`.")
        return rep, stats
    extra = set(deck) - TOP_KEYS
    if extra:
        rep.err("deck", "unknown keys: %s. Allowed: %s." % (", ".join(sorted(extra)), ", ".join(sorted(TOP_KEYS))))
    if deck.get("schema_version") != SCHEMA_VERSION:
        rep.err("deck", "`schema_version` must be %d." % SCHEMA_VERSION)
    if not is_str(deck.get("company")):
        rep.err("deck", "`company` is missing: the name shown on the title slide and in the footer.")
    else:
        check_len(rep, "deck", "company", deck["company"], 26)
    accent = deck.get("accent")
    if accent is not None:
        if not (isinstance(accent, str) and HEX_RE.match(accent)):
            rep.err("deck", "`accent` must be a colour like \"#7a1f2a\".")
        elif contrast(accent, "#fafaf7") < 4.5:
            rep.err("deck", "`accent` %s is too light to read on the paper background (contrast %.1f, needs 4.5). Pick a darker colour."
                    % (accent, contrast(accent, "#fafaf7")))
    slides = deck.get("slides")
    if not isinstance(slides, list) or not slides:
        rep.err("deck", "`slides` must be a list of slides.")
        return rep, stats
    if len(slides) > MAX_SLIDES:
        rep.err("deck", "%d slides. The limit is %d: a seed deck is one slide per idea, and a three-minute pitch has no room for more. Cut or merge slides."
                % (len(slides), MAX_SLIDES))
    elif len(slides) < MIN_SLIDES:
        rep.warn("deck", "only %d slides. Most decks need about 10 to 13 to answer what, why now, how big, why you and how much." % len(slides))
    seen_ids = set()
    for n, s in enumerate(slides, 1):
        t = s.get("type") if isinstance(s, dict) else None
        where = "slide %d (%s)" % (n, t or "?")
        if not isinstance(s, dict):
            rep.err(where, "each slide must be an object.")
            continue
        if t not in TYPES:
            rep.err(where, "unknown slide type. Use one of: %s." % ", ".join(sorted(TYPES)))
            continue
        spec = TYPES[t]
        allowed = COMMON | set(spec["req"]) | set(spec["opt"])
        extra = set(s) - allowed
        if extra:
            rep.err(where, "unknown keys: %s. Allowed for this type: %s." % (", ".join(sorted(extra)), ", ".join(sorted(allowed))))
        for k in spec["req"]:
            if s.get(k) in (None, "", []):
                if k == "headline":
                    rep.err(where, "`headline` is missing. On a chart the headline states the conclusion in words, for example \"Revenue tripled in six months\".")
                else:
                    rep.err(where, "`%s` is missing." % k)
        if "id" in s:
            if not (isinstance(s["id"], str) and re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", s["id"])):
                rep.err(where, "`id` must be lower-case words joined by hyphens.")
            elif s["id"] in seen_ids:
                rep.err(where, "`id` \"%s\" is used twice." % s["id"])
            seen_ids.add(s.get("id"))
        if not is_str(s.get("notes")):
            rep.err(where, "`notes` is missing. Every slide needs speaker notes: what the founder says out loud here.")
        if "build" in s and not isinstance(s["build"], bool):
            rep.err(where, "`build` must be true or false.")
        if "source" in s and not is_str(s["source"]):
            rep.err(where, "`source` must be text.")
        check_type_fields(rep, where, s)

        words, figures = visible_texts(s)
        n_words = count_words(words)
        if n_words > spec["words"]:
            rep.err(where, "%d words on screen; the limit for this type is %d. Keep one idea, cut the rest, and say the detail out loud (put it in `notes`)."
                    % (n_words, spec["words"]))
        elif t in SINGLE_IDEA and n_words > TARGET_WORDS:
            rep.warn(where, "%d words on screen; the target for this type is %d or fewer." % (n_words, TARGET_WORDS))
        shows_number = spec["numeric"] or (t not in NO_DIGIT_RULE and any(has_figure(x) for x in figures))
        if shows_number and not is_str(s.get("source")):
            rep.err(where, "missing source on a number. This slide shows a figure, so it needs a `source` line that names where it comes from (a ledger id such as [S12], or the model file).")
        src = s.get("source") if isinstance(s.get("source"), str) else ""
        for key in PENDING_RE.findall(src):
            rep.err(where, "source still has an unmerged citation [%s]. Merge it into the ledger first." % key)
        if ledger_ids is not None:
            for sid in CITE_RE.findall(src):
                if sid not in ledger_ids:
                    rep.err(where, "source cites [%s], which is not in the ledger." % sid)
            if shows_number and src and not CITE_RE.search(src) and not re.search(
                    r"model|assumption|capital[- ]plan|intake|company records|founder", src, re.I):
                rep.warn(where, "the source line cites no ledger id and names no project file. The fact-checker must confirm it by hand.")
        for text in all_strings(s):
            if "\u2014" in text:
                rep.err(where, "an em dash in \"%s\". Use a full stop, a comma or a colon." % text[:50])
            if EMOJI_RE.search(text):
                rep.err(where, "an emoji or symbol character in \"%s\". Remove it." % text[:50])
            low = text.lower()
            for b in BANNED:
                if re.search(r"\b" + re.escape(b), low):
                    rep.warn(where, "the phrase \"%s\" in \"%s\". Say it in plain words (\"leverage\" is fine only as the finance term)." % (b, text[:50]))
        stats.append(dict(n=n, type=t, id=s.get("id", ""), words=n_words,
                          notes_words=len(str(s.get("notes", "")).split()),
                          numeric=shows_number, source=src))
    types = [s.get("type") for s in slides if isinstance(s, dict)]
    asks = [s.get("amount") for s in slides if isinstance(s, dict) and s.get("type") == "ask" and is_str(s.get("amount"))]
    totals = [s.get("total") for s in slides if isinstance(s, dict) and s.get("type") == "use-of-funds" and is_str(s.get("total"))]
    if asks and totals and amounts(asks[0]) and amounts(totals[0]) and not close(amounts(asks[0])[0], amounts(totals[0])[0], 0.005):
        rep.err("deck", "the `ask` amount (%s) and the `use-of-funds` total (%s) are different." % (asks[0], totals[0]))
    elif asks and totals and asks[0] != totals[0]:
        rep.warn("deck", "write the `use-of-funds` total exactly like the `ask` amount (%s) so it glides between the two slides." % asks[0])
    if types and types[0] != "title":
        rep.warn("deck", "the first slide is not a `title` slide.")
    for need, why in (("ask", "how much you are raising"), ("team", "why you")):
        if need not in types:
            rep.warn("deck", "no `%s` slide. An investor deck must answer %s." % (need, why))
    total_notes = sum(x["notes_words"] for x in stats)
    minutes = total_notes / float(SPEAKING_WPM)
    if minutes > TARGET_MINUTES * 1.15:
        rep.warn("deck", "the notes are %d words, about %.1f minutes out loud. The target is about %d minutes: trim the notes."
                 % (total_notes, minutes, int(TARGET_MINUTES)))
    return rep, stats


# ------------------------------------------------------------ numbers list

def list_numbers(deck):
    """Every figure a slide shows, with its source line: the fact-checker's checklist."""
    rows = []
    for n, s in enumerate(deck.get("slides") or [], 1):
        if not isinstance(s, dict):
            continue
        _, figures = visible_texts(s)
        found = [strip_marks(f) for f in figures if has_figure(f)]
        t = s.get("type")
        if t == "line-chart":
            for se in s.get("series") or []:
                if isinstance(se, dict):
                    vals = ", ".join("-" if v is None else str(v) for v in se.get("values") or [])
                    found.append("%s%s: %s" % (se.get("name", ""), " (forecast)" if se.get("forecast") else "", vals))
        elif t == "bar-chart":
            found = ["%s: %s%s" % (b.get("label"), b.get("display", b.get("value")), " (forecast)" if b.get("forecast") else "")
                     for b in s.get("bars") or [] if isinstance(b, dict)]
        elif t == "bars":
            found = ["%s: %s (%s)" % (r.get("label"), r.get("display", ""), r.get("value")) for r in s.get("rows") or [] if isinstance(r, dict)]
        elif t == "use-of-funds":
            found = [str(s.get("total", ""))] + ["%s: %s" % (i.get("label"), i.get("amount")) for i in s.get("items") or [] if isinstance(i, dict)]
            if has_figure(s.get("milestone", "")):
                found.append(s["milestone"])
        fallback = "(the founders' own facts: check against intake)" if t in NO_DIGIT_RULE else "NO SOURCE"
        for f in found:
            if f:
                rows.append((n, t, f, s.get("source", "") or fallback))
    return rows


def numbers_markdown(deck):
    rows = list_numbers(deck)
    out = ["# Figures in the deck", "",
           "Every number a slide shows, with the source line on that slide. Tick each one against the ledger and the model.", "",
           "| Slide | Type | Figure on screen | Source line |", "|---|---|---|---|"]
    for n, t, f, src in rows:
        out.append("| %d | %s | %s | %s |" % (n, t, f.replace("|", "/"), src.replace("|", "/")))
    if not rows:
        out.append("| | | (no figures) | |")
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------ images

def embed_image(path, base_dir, rep, where):
    if not isinstance(path, str) or not path:
        return path
    if path.startswith("data:"):
        return path
    if re.match(r"^[a-z][a-z0-9+.-]*://", path, re.I):
        rep.err(where, "the image \"%s\" is a web address. The deck must open offline: save the file next to deck.json and give its path." % path[:60])
        return path
    full = path if os.path.isabs(path) else os.path.join(base_dir, path)
    ext = os.path.splitext(full)[1].lower()
    if ext not in IMAGE_TYPES:
        rep.err(where, "the image \"%s\" is not a supported type. Use png, jpg, webp, gif or svg." % path)
        return path
    if not os.path.isfile(full):
        rep.err(where, "the image file was not found: %s" % full)
        return path
    size = os.path.getsize(full)
    if size > MAX_IMAGE_BYTES:
        rep.err(where, "the image \"%s\" is %.1f MB; the limit is %d MB. Resize it to about 1600 pixels wide." % (path, size / 1048576.0, MAX_IMAGE_BYTES // 1048576))
        return path
    if size > WARN_IMAGE_BYTES:
        rep.warn(where, "the image \"%s\" is %.1f MB and makes the deck heavy. About 1600 pixels wide is enough." % (path, size / 1048576.0))
    with open(full, "rb") as fh:
        return "data:%s;base64,%s" % (IMAGE_TYPES[ext], base64.b64encode(fh.read()).decode("ascii"))


def embed_images(deck, base_dir, rep):
    out = json.loads(json.dumps(deck))
    for n, s in enumerate(out.get("slides") or [], 1):
        if not isinstance(s, dict):
            continue
        where = "slide %d (%s)" % (n, s.get("type"))
        if s.get("type") == "image" and "src" in s:
            s["src"] = embed_image(s["src"], base_dir, rep, where)
        if s.get("type") == "title" and s.get("image"):
            s["image"] = embed_image(s["image"], base_dir, rep, where)
        if s.get("type") == "team":
            for m in s.get("members") or []:
                if isinstance(m, dict) and m.get("image"):
                    m["image"] = embed_image(m["image"], base_dir, rep, where)
    return out


# ------------------------------------------------------------------- build

def inject(template_text, deck):
    """Put the deck into the template. `<` is escaped so no text can close the script tag."""
    payload = json.dumps(deck, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    if len(DATA_RE.findall(template_text)) != 1:
        raise ValueError("The template has no single <script id=\"deck-data\"> block. Is assets/deck-template.html intact?")
    out = DATA_RE.sub(lambda m: m.group(1) + payload + m.group(3), template_text, count=1)
    title = html.escape("%s: investor deck" % deck.get("company", "Company"))
    return re.sub(r"<title>.*?</title>", lambda m: "<title>%s</title>" % title, out, count=1)


def extract(html_text):
    m = DATA_RE.search(html_text)
    return json.loads(m.group(2)) if m else None


def external_urls(html_text):
    """Addresses the browser could fetch. The SVG namespace is a name, not a fetch."""
    hits = []
    body = re.sub(r"<!--.*?-->", "", html_text, flags=re.S)
    body = DATA_RE.sub("", body)  # the founder's text may name a website; text is never fetched
    for m in re.finditer(r"""(?:src|href|action|poster)\s*=\s*["']?\s*(?:https?:)?//|url\(\s*["']?\s*(?:https?:)?//|@import|https?://[^\s"'<>)]+""", body, re.I):
        text = m.group(0)
        if "www.w3.org/2000/svg" in body[m.start():m.start() + 40]:
            continue
        hits.append(text[:80])
    return hits


def build(deck, base_dir, template_path, rep):
    with open(template_path, "r", encoding="utf-8") as fh:
        template_text = fh.read()
    embedded = embed_images(deck, base_dir, rep)
    if rep.errors:
        return None
    return inject(template_text, embedded)


# ---------------------------------------------------- headless browser use

def find_browser():
    env = os.environ.get("DECK_BROWSER")
    if env and os.path.isfile(env):
        return env
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"),
        os.path.expandvars(r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"),
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "brave-browser"):
        found = shutil.which(name)
        if found:
            return found
    return None


def file_url(path, query="", frag=""):
    from urllib.request import pathname2url
    url = "file:" + pathname2url(os.path.abspath(path))
    if not url.startswith("file:///"):
        url = "file://" + url[len("file:"):] if url.startswith("file:/") and not url.startswith("file://") else url
    return url + (("?" + query) if query else "") + (("#" + frag) if frag else "")


def run_browser(browser, args, timeout=90):
    profile = tempfile.mkdtemp(prefix="deck-browser-")
    cmd = [browser, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
           "--hide-scrollbars", "--mute-audio", "--user-data-dir=" + profile] + args
    try:
        return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def check_render(html_path, browser):
    """Open ?check in a headless browser and read the deck's own overflow report."""
    res = run_browser(browser, ["--window-size=1920,1080", "--virtual-time-budget=8000", "--dump-dom", file_url(html_path, "check")])
    dom = res.stdout.decode("utf-8", "replace")
    m = re.search(r'<pre id="deck-check"[^>]*>(.*?)</pre>', dom, re.S)
    if not m:
        return None
    return json.loads(html.unescape(m.group(1)))


def make_pdf(html_path, browser, out_pdf):
    """Print the ?print view to a PDF: one slide per page, each at its final step."""
    out_pdf = os.path.abspath(out_pdf)
    run_browser(browser, ["--virtual-time-budget=8000", "--no-pdf-header-footer", "--print-to-pdf=" + out_pdf, file_url(html_path, "print")], timeout=180)
    return os.path.isfile(out_pdf) and os.path.getsize(out_pdf) > 1000


def take_shots(html_path, browser, out_dir, count):
    os.makedirs(out_dir, exist_ok=True)
    made = []
    for i in range(1, count + 1):
        out = os.path.join(os.path.abspath(out_dir), "slide-%02d.png" % i)
        run_browser(browser, ["--window-size=1600,900", "--virtual-time-budget=5000", "--screenshot=" + out, file_url(html_path, "still", "/%d/99" % i)])
        if os.path.isfile(out):
            made.append(out)
    return made


# --------------------------------------------------------------- self-test

def self_test():
    fails = []

    def check(name, cond):
        print(("ok   " if cond else "FAIL ") + name)
        if not cond:
            fails.append(name)

    def errs(deck, ledger=None):
        return "\n".join(validate(deck, ledger)[0].errors)

    def base():
        return {"schema_version": 1, "company": "Test Co", "slides": [
            {"type": "title", "tagline": "We do one thing.", "notes": "Say hello."},
            {"type": "statement", "text": "One _clear_ sentence.", "notes": "Say it."},
            {"type": "stat", "value": "38%", "label": "of shops reorder", "source": "Company records [S1]", "notes": "Explain."},
            {"type": "team", "members": [{"name": "A B", "role": "CEO", "why": "Ran ads for 5 years."}], "notes": "Who we are."},
            {"type": "ask", "amount": "$150,000", "source": "Model, base case", "notes": "Ask."},
        ]}

    check("template exists", os.path.isfile(TEMPLATE))
    with open(TEMPLATE, "r", encoding="utf-8") as fh:
        tpl = fh.read()
    check("template has one data block", len(DATA_RE.findall(tpl)) == 1)
    check("template has no web addresses", external_urls(tpl) == [])
    check("template has no citation-shaped text", not CITE_RE.search(tpl) and not PENDING_RE.search(tpl))
    check("template placeholder deck is valid JSON", isinstance(extract(tpl), dict))

    check("a small valid deck passes", errs(base()) == "")
    d = base(); del d["slides"][2]["source"]
    check("missing source on a number is an error", "missing source on a number" in errs(d))
    d = base(); d["slides"][1]["text"] = "We grew 40% last month."
    check("a figure in a statement needs a source", "missing source on a number" in errs(d))
    d = base(); d["slides"][1]["text"] = "Founded in 2026 in Beirut."
    check("a year alone needs no source", errs(d) == "")
    d = base(); d["slides"] = d["slides"] + [dict(d["slides"][1]) for _ in range(10)]
    check("more than 14 slides is an error", "The limit is 14" in errs(d))
    d = base(); d["slides"][1]["text"] = " ".join(["word"] * 23)
    check("too many words is an error", "words on screen" in errs(d))
    d = base(); d["slides"][1]["type"] = "poem"
    check("unknown type is an error", "unknown slide type" in errs(d))
    d = base(); d["slides"][1]["txet"] = "typo"
    check("unknown key is an error", "unknown keys: txet" in errs(d))
    d = base(); d["slides"][1]["text"] = "A dash \u2014 here."
    check("em dash is an error", "em dash" in errs(d))
    d = base(); del d["slides"][3]["notes"]
    check("missing notes is an error", "`notes` is missing" in errs(d))
    d = base(); d["accent"] = "#ffd400"
    check("an unreadable accent is an error", "too light" in errs(d))
    d = base(); d["slides"].append({"type": "line-chart", "headline": "Up", "x": ["a", "b", "c"], "series": [{"name": "Rev", "values": [1, 2]}], "source": "Model", "notes": "n"})
    check("series length mismatch is an error", "3 labels" in errs(d))
    d = base(); d["slides"].append({"type": "bar-chart", "bars": [{"label": "a", "value": 1}, {"label": "b", "value": 2}], "source": "Model", "notes": "n"})
    check("a chart without a headline is an error", "headline states the conclusion" in errs(d))
    check("a citation outside the ledger is an error", "not in the ledger" in errs(base(), {"S2"}))
    check("a citation inside the ledger passes", errs(base(), {"S1"}) == "")
    d = base(); d["slides"][2]["from"] = "5%"
    check("a `from` of another shape is an error", "same shape" in errs(d))
    d = base(); d["slides"][0]["notes"] = " ".join(["word"] * 600)
    check("long notes give a time warning", any("minutes out loud" in w for w in validate(d)[0].warnings))
    mk = {"type": "market", "tam": {"value": "$43.2M", "label": "All", "math": "12,000 shops × $3,600 a year"},
          "sam": {"value": "$14.4M", "label": "Reach", "math": "4,000 shops × $3,600 a year"},
          "som": {"value": "$1.44M", "label": "Win", "math": "400 shops × $3,600 a year"}, "source": "Ledger [S1]", "notes": "n"}
    d = base(); d["slides"].append(mk)
    check("a market slide with correct sums passes", errs(d) == "")
    d = base(); bad = json.loads(json.dumps(mk)); bad["tam"]["value"] = "$50M"; d["slides"].append(bad)
    check("a market sum that does not give the value is an error", "does not give" in errs(d))
    d = base(); d["slides"].append({"type": "use-of-funds", "total": "$150,000", "items": [{"label": "People", "amount": 100000}, {"label": "Tools", "amount": 40000}], "source": "Plan", "notes": "n"})
    check("use of funds that does not add up is an error", "add up to 140,000" in errs(d))
    d = base(); d["slides"].append({"type": "use-of-funds", "total": "$90,000", "items": [{"label": "People", "amount": 50000}, {"label": "Tools", "amount": 40000}], "source": "Plan", "notes": "n"})
    check("an ask that differs from the use-of-funds total is an error", "are different" in errs(d))
    d = base(); d["slides"].append({"type": "business-model", "parts": [{"value": "$300", "label": "a month"}, {"value": "20", "label": "clients"}, {"value": "$7,000", "label": "a month"}], "source": "Model", "notes": "n"})
    check("a business model that does not multiply is an error", "do not multiply" in errs(d))
    nums = [r[2] for r in list_numbers(base())]
    check("list-numbers includes stat and ask", "38%" in nums and "$150,000" in nums)

    tmp = tempfile.mkdtemp(prefix="deck-selftest-")
    try:
        # 1x1 PNG
        png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==")
        with open(os.path.join(tmp, "team.png"), "wb") as fh:
            fh.write(png)
        d = base()
        d["slides"][3]["members"][0]["image"] = "team.png"
        d["slides"][1]["text"] = "Safe </script><script>alert(1)</script> text."
        rep = Report()
        out = build(d, tmp, TEMPLATE, rep)
        check("build works", out is not None and not rep.errors)
        check("image is embedded as a data URI", out is not None and "data:image/png;base64," in out)
        check("text cannot close the script tag", out is not None and out.count("</script>") == tpl.count("</script>"))
        back = extract(out) if out else None
        check("the deck reads back unchanged", back is not None and back["slides"][1]["text"] == d["slides"][1]["text"] and back["company"] == "Test Co")
        check("the built file has no web addresses", out is not None and external_urls(out) == [])
        d = base(); d["slides"][3]["members"][0]["image"] = "https://example.com/a.png"
        rep = Report(); build(d, tmp, TEMPLATE, rep)
        check("a web image is refused", any("must open offline" in e for e in rep.errors))
        d = base(); d["slides"][3]["members"][0]["image"] = "missing.png"
        rep = Report(); build(d, tmp, TEMPLATE, rep)
        check("a missing image is an error", any("not found" in e for e in rep.errors))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    if os.path.isfile(SAMPLE):
        with open(SAMPLE, "r", encoding="utf-8") as fh:
            sample = json.load(fh)
        rep, stats = validate(sample)
        check("the sample deck has no errors", not rep.errors)
        check("the sample deck has 11 to 13 slides", 11 <= len(stats) <= 13)
        check("the sample deck says it is illustrative", bool(sample.get("illustrative")))
    else:
        check("the sample deck exists", False)

    every = os.path.join(HERE, "..", "tests", "all-types.json")
    if os.path.isfile(every):
        with open(every, "r", encoding="utf-8") as fh:
            deck_all = json.load(fh)
        rep, stats = validate(deck_all)
        check("the all-types test deck has no errors", not rep.errors)
        check("the all-types test deck covers every slide type", {x["type"] for x in stats} | {"ask", "comparison", "market", "business-model", "statement"} >= set(TYPES))
        rep2 = Report()
        check("the all-types test deck builds with its images", build(deck_all, os.path.dirname(os.path.abspath(every)), TEMPLATE, rep2) is not None and not rep2.errors)

    print("\n%s" % ("self-test passed" if not fails else "self-test FAILED: %d check(s)" % len(fails)))
    return 0 if not fails else 1


# -------------------------------------------------------------------- main

class Tee:
    """Print to the screen and keep a copy for the report file."""

    def __init__(self, stream):
        self.stream, self.lines = stream, []

    def write(self, text):
        self.stream.write(text)
        self.lines.append(text)

    def flush(self):
        self.stream.flush()


def load_ledger(path):
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    items = data.get("sources") if isinstance(data, dict) else data
    return {s.get("id") for s in items or [] if isinstance(s, dict) and s.get("id")}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check deck.json and build one self-contained deck.html.")
    ap.add_argument("deck", nargs="?", help="path to deck.json")
    ap.add_argument("-o", "--output", help="where to write the HTML (default: deck.html next to deck.json)")
    ap.add_argument("--template", default=TEMPLATE, help=argparse.SUPPRESS)
    ap.add_argument("--ledger", help="path to sources.json; every [S12] in a source line must be in it")
    ap.add_argument("--check", action="store_true", help="check only; write nothing")
    ap.add_argument("--list-numbers", action="store_true", help="print every figure on every slide with its source line (Markdown)")
    ap.add_argument("--check-render", action="store_true", help="after building, open the deck in a headless Chrome, Chromium or Edge and report text that overflows")
    ap.add_argument("--shots", metavar="DIR", help="after building, save one PNG per slide (final step) into DIR")
    ap.add_argument("--report", metavar="FILE", help="also save everything this run prints to FILE (the build report)")
    ap.add_argument("--numbers", metavar="FILE", help="also write the list of figures and source lines to FILE (Markdown)")
    ap.add_argument("--pdf", metavar="FILE", help="after building, print the deck to a PDF (one slide per page) with a headless browser")
    ap.add_argument("--self-test", action="store_true", help="run the built-in tests and exit")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()
    if not args.deck:
        ap.error("give the path to deck.json (or use --self-test)")
    if not args.report:
        return run(args)
    tee = Tee(sys.stdout)
    sys.stdout = tee
    try:
        import datetime
        print("Build report for %s, %s" % (os.path.abspath(args.deck), datetime.datetime.now().strftime("%Y-%m-%d %H:%M")))
        code = run(args)
        print("Result: %s" % ("deck written, no errors" if code == 0 and not args.check else "valid" if code == 0 else "FAILED"))
    finally:
        sys.stdout = tee.stream
        try:
            with open(args.report, "w", encoding="utf-8") as fh:
                fh.write("".join(tee.lines))
        except OSError as e:
            print("note: could not write the report file (%s)." % e)
    return code


def run(args):
    try:
        with open(args.deck, "r", encoding="utf-8") as fh:
            deck = json.load(fh)
    except FileNotFoundError:
        print("error: file not found: %s" % args.deck)
        return 1
    except json.JSONDecodeError as e:
        print("error: %s is not valid JSON (line %d, column %d: %s)." % (args.deck, e.lineno, e.colno, e.msg))
        return 1

    if args.list_numbers:
        print(numbers_markdown(deck))
        return 0
    if args.numbers:
        try:
            with open(args.numbers, "w", encoding="utf-8") as fh:
                fh.write(numbers_markdown(deck))
        except OSError as e:
            print("note: could not write the figures list (%s)." % e)

    ledger_ids = None
    if args.ledger:
        try:
            ledger_ids = load_ledger(args.ledger)
        except (OSError, ValueError) as e:
            print("error: cannot read the ledger %s (%s)." % (args.ledger, e))
            return 1

    rep, stats = validate(deck, ledger_ids)
    out_html = None
    base_dir = os.path.dirname(os.path.abspath(args.deck))
    if not rep.errors:
        try:
            out_html = build(deck, base_dir, args.template, rep)
        except (OSError, ValueError) as e:
            rep.err("build", str(e))

    for w in rep.warnings:
        print("warning: " + w)
    if rep.errors:
        for e in rep.errors:
            print("error: " + e)
        print("\n%d error(s). Nothing was written. Fix deck.json and run again." % len(rep.errors))
        return 1

    total_notes = sum(x["notes_words"] for x in stats)
    print("Slides: %d. Words on screen per slide: %s." % (len(stats), ", ".join("%d" % x["words"] for x in stats)))
    print("Notes: %d words, about %.1f minutes at speaking pace." % (total_notes, total_notes / float(SPEAKING_WPM)))
    if args.check:
        print("ok: deck.json is valid (%d warning(s))." % len(rep.warnings))
        return 0

    out_path = args.output or os.path.join(base_dir, "deck.html")
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(out_html)
    print("ok: wrote %s (%.0f KB). Open it in a browser. Add ?print to the address for the PDF view." % (out_path, os.path.getsize(out_path) / 1024.0))

    if args.check_render or args.shots or args.pdf:
        browser = find_browser()
        if not browser:
            print("note: no Chrome, Chromium or Edge found, so the render check, screenshots and PDF were skipped. Open the deck and click through every slide by hand.")
            return 0
        if args.check_render:
            try:
                result = check_render(out_path, browser)
            except (OSError, subprocess.SubprocessError, ValueError) as e:
                result = None
                print("note: the render check could not run (%s)." % e)
            if result is None:
                print("note: the render check gave no report. Open the deck and click through every slide by hand.")
            elif result.get("ok"):
                print("ok: render check passed. Nothing overflows on %d slides." % result.get("slides", 0))
            else:
                for p in result.get("problems", []):
                    print("render: slide %s (%s): %s" % (p.get("slide"), p.get("id"), p.get("issue")))
                print("%d layout problem(s). Shorten the text on those slides and build again." % len(result.get("problems", [])))
                return 1
        if args.shots:
            made = take_shots(out_path, browser, args.shots, len(stats))
            print("ok: saved %d screenshot(s) in %s." % (len(made), os.path.abspath(args.shots)))
        if args.pdf:
            try:
                ok = make_pdf(out_path, browser, args.pdf)
            except (OSError, subprocess.SubprocessError) as e:
                ok = False
                print("note: the PDF could not be made (%s)." % e)
            print("ok: wrote %s." % os.path.abspath(args.pdf) if ok else
                  "note: no PDF was written. Open the deck with ?print at the end of the address and print to PDF by hand.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
