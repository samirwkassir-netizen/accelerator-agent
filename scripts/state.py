#!/usr/bin/env python3
"""Accelerator Agent state tool.

One small command-line tool that owns every write to a founder's project
state. Skills call it instead of editing state.json by hand, so the state is
always valid and the order of the quality loop is enforced in code:

  scout -> generate -> fact-check -> critic -> gate

Standard library only. Python 3.8 or newer.

Usage:
  state.py <command> [options]
  state.py --self-test

Run `state.py --help` for the list of commands.
"""

import argparse
import datetime as _dt
import json
import os
import re
import shutil
import sys
import tempfile
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

try:  # POSIX only. On Windows the tool still works, without the lock.
    import fcntl
except ImportError:  # pragma: no cover
    fcntl = None

SCHEMA_VERSION = 1
MAX_ROUNDS = 3  # critic rounds per stage, and answer rounds per objection

# (stage id, folder number, primary output relative to the project folder)
STAGES = [
    ("intake", "00", "00-intake/intake.md"),
    ("market-research", "01", "01-market-research/market-research.md"),
    ("devils-advocate", "02", "02-devils-advocate/case-against.md"),
    ("positioning", "03", "03-positioning/positioning.md"),
    ("capital-plan", "04", "04-capital-plan/capital-plan.md"),
    ("financing-map", "05", "05-financing-map/financing-map.md"),
    ("forecast-valuation", "06", "06-forecast-valuation/model.xlsx"),
    ("investor-deck", "07", "07-investor-deck/deck.html"),
    ("launch-kit", "08", "08-launch-kit/landing/index.html"),
]
STAGE_IDS = [s[0] for s in STAGES]
STAGE_NUM = {s[0]: s[1] for s in STAGES}
STAGE_PRIMARY = {s[0]: s[2] for s in STAGES}
# The first three stages are the promise of the product: understand the idea,
# research it, argue against it. They can never be skipped.
UNSKIPPABLE = ("intake", "market-research", "devils-advocate")

STATUSES = ("pending", "in_progress", "awaiting_gate", "passed", "skipped", "killed")
GATE_DECISIONS = ("pass", "revise", "stop", "rework", "kill")
IDEA_TYPES = ("product", "service", "software", "marketplace")
VERDICTS = ("undecided", "proceed", "proceed_against_advice", "rework", "killed", "refused")
RECOMMENDATIONS = ("proceed", "rework", "kill", "refuse")
SEVERITIES = ("fatal", "major", "minor")
OBJECTION_KINDS = ("failure_pattern", "competitor", "unit_economics", "founder_constraint", "legal", "other")
# Objections of these kinds argue from the founder's own numbers, so they may
# have no outside source. Every other kind needs at least one ledger source.
KINDS_WITHOUT_SOURCES = ("unit_economics", "founder_constraint")
OBJECTION_STATUSES = ("open", "answered", "closed", "conceded")
NO_ANSWER = "No answer given."

SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SOURCE_ID_RE = re.compile(r"^S[1-9][0-9]*$")
OBJECTION_ID_RE = re.compile(r"^O[1-9][0-9]*$")
DATE_RE = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?$")
CITE_RE = re.compile(r"\[(S[1-9][0-9]*)\]")
PENDING_CITE_RE = re.compile(r"\[(N[1-9][0-9]*)\]")
LINT_EXTENSIONS = (".md", ".html", ".json", ".csv", ".txt")

STAGE_SUBDIRS = [
    "00-intake", "01-market-research", "02-devils-advocate", "03-positioning",
    "04-capital-plan", "05-financing-map", "06-forecast-valuation",
    "07-investor-deck", "08-launch-kit", "research/freshness", "reviews",
]


class StateError(Exception):
    """A problem the caller can fix. Printed as one clear message."""


# ---------------------------------------------------------------- utilities

def now_iso():
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def today():
    return _dt.date.today().isoformat()


def slugify(text):
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    slug = "-".join(slug.split("-")[:6])[:60].strip("-")
    if not slug:
        raise StateError("Cannot make a slug from %r. Pass --slug with letters or digits." % text)
    return slug


def normalise_url(url):
    """Stable form of a URL, used to give one source one id."""
    parts = urlsplit(url.strip())
    if parts.scheme not in ("http", "https") or not parts.netloc:
        raise StateError("Source url must start with http:// or https:// (got %r)." % url)
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
             if not k.lower().startswith("utm_")]
    path = parts.path.rstrip("/") or "/"
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, urlencode(query), ""))


def read_json(path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        raise StateError("File not found: %s" % path)
    except json.JSONDecodeError as exc:
        raise StateError("%s is not valid JSON: %s" % (path, exc))


def write_json(path, data):
    """Write atomically: a crash never leaves a half-written state file."""
    folder = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


class Lock:
    """One writer at a time per project (subagent results can land together)."""

    def __init__(self, project):
        self.path = os.path.join(project, ".state.lock")
        self.fh = None

    def __enter__(self):
        if fcntl is not None:
            self.fh = open(self.path, "w")
            fcntl.flock(self.fh, fcntl.LOCK_EX)
        return self

    def __exit__(self, *exc):
        if self.fh is not None:
            fcntl.flock(self.fh, fcntl.LOCK_UN)
            self.fh.close()


def project_path(path):
    project = os.path.abspath(path)
    if not os.path.isfile(os.path.join(project, "state.json")):
        raise StateError(
            "%s is not a project folder (no state.json). Pass the folder that "
            "`init` printed, for example accelerator/my-idea." % project)
    return project


def load(project):
    return read_json(os.path.join(project, "state.json"))


def load_sources(project):
    return read_json(os.path.join(project, "sources.json"))


def save(project, state, sources=None):
    """Validate, write, and refresh the human dashboard. Refuses bad state."""
    state["updated"] = now_iso()
    if sources is None:
        sources = load_sources(project)
    errors = validate_state(state, sources) + validate_sources(sources)
    if errors:
        raise StateError("Refusing to write invalid state:\n  - " + "\n  - ".join(errors))
    write_json(os.path.join(project, "sources.json"), sources)
    write_json(os.path.join(project, "state.json"), state)
    render(project, state, sources)


def new_stage_record():
    return {
        "status": "pending",
        "rounds": 0,
        "factcheck_round": 0,
        "critic_score": None,
        "critic_pass": None,
        "gate": {"decision": None, "at": None, "note": None},
    }


def new_state(slug, one_liner, idea_type):
    stamp = now_iso()
    return {
        "schema_version": SCHEMA_VERSION,
        "idea_slug": slug,
        "created": stamp,
        "updated": stamp,
        "founder": {"country": None, "capital_usd": None, "hours_per_week": None,
                    "skills": [], "team": []},
        "idea": {"one_liner": one_liner, "type": idea_type},
        "stages": {sid: new_stage_record() for sid in STAGE_IDS},
        "objections": [],
        "recommendation": {"value": None, "reason": None, "would_change_mind": []},
        "verdict": "undecided",
        "reworks": 0,
    }


# --------------------------------------------------------------- validation

def validate_sources(sources):
    errors = []
    if not isinstance(sources, dict) or not isinstance(sources.get("sources"), list):
        return ["sources.json must be an object with a `sources` list."]
    if sources.get("schema_version") != SCHEMA_VERSION:
        errors.append("sources.json schema_version must be %d." % SCHEMA_VERSION)
    seen_ids, seen_urls = set(), set()
    for i, src in enumerate(sources["sources"]):
        where = "sources[%d]" % i
        if not isinstance(src, dict):
            errors.append("%s must be an object." % where)
            continue
        sid = src.get("id")
        if not isinstance(sid, str) or not SOURCE_ID_RE.match(sid):
            errors.append("%s.id must look like S12." % where)
        elif sid in seen_ids:
            errors.append("%s.id %s is used twice." % (where, sid))
        seen_ids.add(sid)
        for key in ("url", "title", "publisher", "retrieved"):
            if not isinstance(src.get(key), str) or not src[key].strip():
                errors.append("%s.%s is required." % (where, key))
        if isinstance(src.get("url"), str):
            try:
                norm = normalise_url(src["url"])
                if norm in seen_urls:
                    errors.append("%s.url is already in the ledger." % where)
                seen_urls.add(norm)
            except StateError as exc:
                errors.append("%s: %s" % (where, exc))
        if isinstance(src.get("retrieved"), str) and not re.match(r"^\d{4}-\d{2}-\d{2}$", src["retrieved"]):
            errors.append("%s.retrieved must be YYYY-MM-DD." % where)
        published = src.get("published")
        if published is not None and not (isinstance(published, str) and DATE_RE.match(published)):
            errors.append("%s.published must be null, YYYY, YYYY-MM or YYYY-MM-DD." % where)
    return errors


def validate_state(state, sources):
    errors = []
    if not isinstance(state, dict):
        return ["state.json must be an object."]
    expected = set(new_state("x", "x", "product").keys())
    for key in sorted(set(state.keys()) - expected):
        errors.append("Unknown top-level key %r." % key)
    for key in sorted(expected - set(state.keys())):
        errors.append("Missing top-level key %r." % key)
    if errors:
        return errors

    if state["schema_version"] != SCHEMA_VERSION:
        errors.append("schema_version must be %d." % SCHEMA_VERSION)
    if not isinstance(state["idea_slug"], str) or not SLUG_RE.match(state["idea_slug"]):
        errors.append("idea_slug must be lowercase words joined by hyphens.")

    founder = state["founder"]
    if not isinstance(founder, dict):
        errors.append("founder must be an object.")
    else:
        for key in ("capital_usd", "hours_per_week"):
            value = founder.get(key)
            if value is not None and not (isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0):
                errors.append("founder.%s must be null or a number that is zero or more." % key)
        hours = founder.get("hours_per_week")
        if isinstance(hours, (int, float)) and hours > 168:
            errors.append("founder.hours_per_week cannot be more than 168.")
        if founder.get("country") is not None and not isinstance(founder.get("country"), str):
            errors.append("founder.country must be null or text.")
        for key in ("skills", "team"):
            if not (isinstance(founder.get(key), list) and all(isinstance(x, str) for x in founder[key])):
                errors.append("founder.%s must be a list of text items." % key)

    idea = state["idea"]
    if not isinstance(idea, dict) or not isinstance(idea.get("one_liner"), str) or not idea["one_liner"].strip():
        errors.append("idea.one_liner is required.")
    elif idea.get("type") not in IDEA_TYPES:
        errors.append("idea.type must be one of: %s." % ", ".join(IDEA_TYPES))

    if state["verdict"] not in VERDICTS:
        errors.append("verdict must be one of: %s." % ", ".join(VERDICTS))

    rec = state["recommendation"]
    if not isinstance(rec, dict) or rec.get("value") not in (None,) + RECOMMENDATIONS:
        errors.append("recommendation.value must be null or one of: %s." % ", ".join(RECOMMENDATIONS))
    elif not isinstance(rec.get("would_change_mind"), list):
        errors.append("recommendation.would_change_mind must be a list.")

    stages = state["stages"]
    if not isinstance(stages, dict) or list(stages.keys()) != STAGE_IDS:
        errors.append("stages must hold exactly these ids in order: %s." % ", ".join(STAGE_IDS))
        return errors
    for sid in STAGE_IDS:
        rec_ = stages[sid]
        where = "stages.%s" % sid
        if not isinstance(rec_, dict) or set(rec_.keys()) != set(new_stage_record().keys()):
            errors.append("%s must have exactly: %s." % (where, ", ".join(new_stage_record().keys())))
            continue
        if rec_["status"] not in STATUSES:
            errors.append("%s.status must be one of: %s." % (where, ", ".join(STATUSES)))
        for key in ("rounds", "factcheck_round"):
            limit = MAX_ROUNDS if key == "rounds" else MAX_ROUNDS + 1
            if not (isinstance(rec_[key], int) and not isinstance(rec_[key], bool) and 0 <= rec_[key] <= limit):
                errors.append("%s.%s must be a whole number from 0 to %d." % (where, key, limit))
        score = rec_["critic_score"]
        if score is not None and not (isinstance(score, (int, float)) and not isinstance(score, bool) and 0 <= score <= 1):
            errors.append("%s.critic_score must be null or between 0 and 1." % where)
        if rec_["critic_pass"] not in (None, True, False):
            errors.append("%s.critic_pass must be null, true or false." % where)
        gate = rec_["gate"]
        if not isinstance(gate, dict) or set(gate.keys()) != {"decision", "at", "note"}:
            errors.append("%s.gate must have decision, at and note." % where)
        elif gate["decision"] not in (None,) + GATE_DECISIONS:
            errors.append("%s.gate.decision must be null or one of: %s." % (where, ", ".join(GATE_DECISIONS)))
        elif rec_["status"] == "passed" and gate["decision"] != "pass":
            errors.append("%s is passed but its gate decision is not `pass`." % where)
        if rec_["status"] == "skipped" and sid in UNSKIPPABLE:
            errors.append("%s can never be skipped." % where)

    # The core promise, enforced: nothing after the devil's advocate may start
    # until that stage has been passed.
    da_done = stages["devils-advocate"]["status"] == "passed"
    for sid in STAGE_IDS[STAGE_IDS.index("devils-advocate") + 1:]:
        if stages[sid]["status"] not in ("pending", "skipped") and not da_done:
            errors.append("stages.%s cannot start before devils-advocate is passed." % sid)
    if state["verdict"] in ("killed", "refused", "rework"):
        for sid in STAGE_IDS:
            if stages[sid]["status"] in ("in_progress", "awaiting_gate"):
                errors.append("verdict is %s, so stages.%s cannot be %s."
                              % (state["verdict"], sid, stages[sid]["status"]))

    ledger = {s.get("id") for s in sources.get("sources", []) if isinstance(s, dict)} \
        if isinstance(sources, dict) and isinstance(sources.get("sources"), list) else set()
    objections = state["objections"]
    if not isinstance(objections, list):
        errors.append("objections must be a list.")
        return errors
    seen = set()
    for i, obj in enumerate(objections):
        where = "objections[%d]" % i
        keys = {"id", "text", "kind", "evidence", "severity", "status",
                "founder_answer", "rebuttal", "closing_reason", "rounds"}
        if not isinstance(obj, dict) or set(obj.keys()) != keys:
            errors.append("%s must have exactly: %s." % (where, ", ".join(sorted(keys))))
            continue
        if not isinstance(obj["id"], str) or not OBJECTION_ID_RE.match(obj["id"]) or obj["id"] in seen:
            errors.append("%s.id must look like O3 and be unique." % where)
        seen.add(obj["id"])
        if not isinstance(obj["text"], str) or len(obj["text"].strip()) < 20:
            errors.append("%s.text must be a full sentence (20 characters or more)." % where)
        if obj["kind"] not in OBJECTION_KINDS:
            errors.append("%s.kind must be one of: %s." % (where, ", ".join(OBJECTION_KINDS)))
        if obj["severity"] not in SEVERITIES:
            errors.append("%s.severity must be one of: %s." % (where, ", ".join(SEVERITIES)))
        if obj["status"] not in OBJECTION_STATUSES:
            errors.append("%s.status must be one of: %s." % (where, ", ".join(OBJECTION_STATUSES)))
        evidence = obj["evidence"]
        if not (isinstance(evidence, list) and all(isinstance(e, str) for e in evidence)):
            errors.append("%s.evidence must be a list of source ids." % where)
        else:
            for eid in evidence:
                if eid not in ledger:
                    errors.append("%s.evidence cites %s, which is not in sources.json." % (where, eid))
            if not evidence and obj["kind"] not in KINDS_WITHOUT_SOURCES:
                errors.append("%s is a %s objection and needs at least one source." % (where, obj["kind"]))
        if not (isinstance(obj["rounds"], int) and 0 <= obj["rounds"] <= MAX_ROUNDS):
            errors.append("%s.rounds must be from 0 to %d." % (where, MAX_ROUNDS))
        answered = isinstance(obj["founder_answer"], str) and obj["founder_answer"].strip() \
            and obj["founder_answer"].strip() != NO_ANSWER
        if obj["status"] == "closed":
            if not answered:
                errors.append("%s is closed but the founder gave no answer." % where)
            if not (isinstance(obj["closing_reason"], str) and len(obj["closing_reason"].strip()) >= 20):
                errors.append("%s is closed without a closing_reason that says what evidence or plan closed it." % where)
        if obj["status"] == "conceded" and not answered:
            errors.append("%s is conceded but the founder's own words are missing from founder_answer." % where)
        if obj["status"] == "answered" and not (isinstance(obj["rebuttal"], str) and obj["rebuttal"].strip()) \
                and obj["founder_answer"] is None:
            errors.append("%s is answered but has neither a founder_answer nor a rebuttal." % where)

    rec_value = rec.get("value") if isinstance(rec, dict) else None
    if rec_value == "proceed":
        problem = proceed_blocker(objections)
        if problem:
            errors.append("recommendation cannot be `proceed`: %s" % problem)
    return errors


def proceed_blocker(objections):
    """The yes-man guard. Returns why `proceed` is not allowed, or None."""
    fatal = [o["id"] for o in objections if isinstance(o, dict)
             and o.get("severity") == "fatal" and o.get("status") != "closed"]
    major = [o["id"] for o in objections if isinstance(o, dict)
             and o.get("severity") == "major" and o.get("status") != "closed"]
    if fatal:
        return "fatal objection(s) not closed: %s." % ", ".join(fatal)
    if len(major) > 1:
        return "more than one major objection not closed: %s." % ", ".join(major)
    return None


# ---------------------------------------------------------------- rendering

def review_path(project, stage, kind, round_no=None):
    name = "%s-%s.%s" % (STAGE_NUM[stage], stage, kind)
    if round_no is not None:
        name += "-r%d" % round_no
    return os.path.join(project, "reviews", name + ".md")


def next_step(project, state):
    """Where the run is and what to do next. Computed only from disk."""
    out = {"project": project, "verdict": state["verdict"], "done": False,
           "stage": None, "number": None, "status": None, "step": None,
           "round": None, "reason": ""}
    if state["verdict"] in ("killed", "refused"):
        out.update(done=True, reason="The run stopped with verdict `%s`." % state["verdict"])
        return out
    if state["verdict"] == "rework":
        out.update(done=True, reason="The founder chose to rework the idea. Run `rework` to archive "
                                     "this version and start again from intake.")
        return out
    for sid in STAGE_IDS:
        rec = state["stages"][sid]
        if rec["status"] in ("passed", "skipped"):
            continue
        out.update(stage=sid, number=STAGE_NUM[sid], status=rec["status"])
        if rec["status"] == "killed":
            out.update(done=True, reason="Stage %s was killed." % sid)
        elif rec["status"] == "awaiting_gate":
            out.update(step="gate", round=rec["rounds"],
                       reason="Reviews are done. Show the founder the summary and ask for a gate decision.")
        elif not os.path.isfile(os.path.join(project, "research", "freshness", sid + ".md")):
            out.update(step="scout", round=1, reason="No freshness note yet for this stage.")
        elif not os.path.isfile(os.path.join(project, STAGE_PRIMARY[sid])):
            out.update(step="generate", round=1,
                       reason="Stage output %s does not exist yet." % STAGE_PRIMARY[sid])
        elif rec["gate"]["decision"] == "revise" and rec["factcheck_round"] == 0:
            # Reopened at the gate: the old output is still on disk, so its
            # existence says nothing about whether the change was made.
            out.update(step="revise", round=1,
                       reason="The founder asked for a change at the gate: %s Make it, then fact-check."
                              % (rec["gate"]["note"] or "see their note."))
        elif rec["factcheck_round"] <= rec["rounds"]:
            if rec["rounds"] == 0:
                out.update(step="fact-check", round=1, reason="Output exists but has not been fact-checked.")
            else:
                out.update(step="revise", round=rec["rounds"] + 1,
                           reason="Critic round %d failed. Revise, fact-check the changes, then run `check`."
                                  % rec["rounds"])
        else:
            out.update(step="critic", round=rec["rounds"] + 1,
                       reason="Fact-check is applied. Score the output against the rubric.")
        return out
    out.update(done=True, reason="All stages are passed or skipped.")
    return out


def render(project, state, sources):
    write_text(os.path.join(project, "README.md"), render_dashboard(project, state, sources))
    write_text(os.path.join(project, "02-devils-advocate", "objections.md"), render_objections(state))


def render_dashboard(project, state, sources):
    nxt = next_step(project, state)
    lines = ["# %s" % state["idea"]["one_liner"], "",
             "This page is written by the Accelerator Agent. Do not edit it by hand: it is "
             "rebuilt from `state.json` after every step.", ""]
    verdict_text = {
        "undecided": "Not decided yet. The devil's advocate has not finished.",
        "proceed": "Proceed. The idea survived the devil's advocate.",
        "proceed_against_advice": "Proceeding against the devil's advocate's advice. "
                                  "The objections that are not closed are listed below and carry into every later stage.",
        "rework": "Rework. The founder chose to change the idea and start again.",
        "killed": "Killed. The founder stopped this idea.",
        "refused": "Refused. The agent will not help with this idea.",
    }[state["verdict"]]
    lines += ["**Verdict:** %s" % verdict_text, ""]
    rec = state["recommendation"]
    if rec["value"]:
        lines += ["**Devil's advocate recommends:** %s. %s" % (rec["value"], rec["reason"] or ""), ""]
    if nxt["done"]:
        lines += ["**Next:** nothing to run. %s" % nxt["reason"], ""]
    else:
        lines += ["**Next:** stage %s `%s`, step `%s`. %s" % (nxt["number"], nxt["stage"], nxt["step"], nxt["reason"]),
                  "", "Run `/accelerator:start` to continue from here.", ""]
    lines += ["## Stages", "",
              "| # | Stage | Status | Critic rounds | Critic score | Gate |",
              "|---|---|---|---|---|---|"]
    for sid in STAGE_IDS:
        rec_ = state["stages"][sid]
        score = "" if rec_["critic_score"] is None else "%.2f%s" % (
            rec_["critic_score"], "" if rec_["critic_pass"] else " (did not pass)")
        gate = rec_["gate"]
        gate_text = "" if not gate["decision"] else "%s on %s" % (gate["decision"], (gate["at"] or "")[:10])
        # A rework also ends the stage, but the idea can come back: do not call it killed.
        status = "to rework" if gate["decision"] == "rework" else rec_["status"].replace("_", " ")
        lines.append("| %s | %s | %s | %d | %s | %s |" % (
            STAGE_NUM[sid], sid, status, rec_["rounds"], score, gate_text))
    founder = state["founder"]
    lines += ["", "## Founder", "",
              "- Country: %s" % (founder["country"] or "not set"),
              "- Capital the founder can put in: %s" % (
                  "not set" if founder["capital_usd"] is None else "USD {:,.0f}".format(founder["capital_usd"])),
              "- Hours per week: %s" % ("not set" if founder["hours_per_week"] is None else founder["hours_per_week"]),
              "- Skills: %s" % (", ".join(founder["skills"]) or "not set"),
              "- Team: %s" % (", ".join(founder["team"]) or "not set"),
              "- Idea type: %s" % state["idea"]["type"], ""]
    objections = state["objections"]
    if objections:
        counts = {s: sum(1 for o in objections if o["status"] == s) for s in OBJECTION_STATUSES}
        lines += ["## Objections", "",
                  "%d raised: %d closed, %d conceded, %d answered but not closed, %d open. "
                  "Full list: [objections.md](02-devils-advocate/objections.md)." % (
                      len(objections), counts["closed"], counts["conceded"], counts["answered"], counts["open"]), ""]
        for obj in objections:
            if obj["status"] != "closed":
                lines.append("- %s (%s, %s): %s" % (obj["id"], obj["severity"], obj["status"], obj["text"]))
        lines.append("")
    lines += ["## Sources", "",
              "%d sources in [sources.json](sources.json). Claims in every document cite them like `[S1]`."
              % len(sources["sources"]), "",
              "Last updated %s." % state["updated"], ""]
    return "\n".join(lines)


def render_objections(state):
    lines = ["# Objections", "",
             "This file mirrors `state.json`. It is rebuilt after every change, so edit nothing here.", ""]
    rec = state["recommendation"]
    if rec["value"]:
        lines += ["## Recommendation: %s" % rec["value"], "", rec["reason"] or "", ""]
        if rec["would_change_mind"]:
            lines += ["What would change this recommendation:", ""]
            lines += ["- %s" % item for item in rec["would_change_mind"]]
            lines.append("")
    if not state["objections"]:
        lines += ["No objections recorded yet.", ""]
    for obj in state["objections"]:
        cites = " ".join("[%s]" % e for e in obj["evidence"]) or "the founder's own numbers"
        lines += ["## %s: %s, %s, %s" % (obj["id"], obj["severity"], obj["kind"].replace("_", " "), obj["status"]),
                  "", obj["text"], "", "Evidence: %s" % cites, ""]
        if obj["founder_answer"]:
            lines += ["Founder's answer (round %d): %s" % (obj["rounds"], obj["founder_answer"]), ""]
        if obj["status"] == "closed":
            lines += ["Closed because: %s" % obj["closing_reason"], ""]
        elif obj["status"] == "conceded":
            lines += ["Conceded. %s" % (obj["closing_reason"] or "The founder accepts this risk."), ""]
        elif obj["rebuttal"]:
            lines += ["Why this is not closed: %s" % obj["rebuttal"], ""]
    return "\n".join(lines)


# ----------------------------------------------------------------- commands

def cmd_slug(args):
    print(slugify(args.text))


def cmd_init(args):
    slug = args.slug or slugify(args.one_liner)
    if not SLUG_RE.match(slug) or len(slug) > 60:
        raise StateError("Slug %r must be lowercase words joined by hyphens, 60 characters at most." % slug)
    project = os.path.join(os.path.abspath(args.base_dir), "accelerator", slug)
    if os.path.isfile(os.path.join(project, "state.json")):
        print(json.dumps({"project": project, "created": False,
                          "note": "Project already exists. Resume it instead of creating it again."}))
        return
    for sub in STAGE_SUBDIRS:
        os.makedirs(os.path.join(project, sub), exist_ok=True)
    state = new_state(slug, args.one_liner.strip(), args.type)
    sources = {"schema_version": SCHEMA_VERSION, "sources": []}
    write_json(os.path.join(project, "sources.json"), sources)
    save(project, state, sources)
    print(json.dumps({"project": project, "created": True}))


def cmd_validate(args):
    project = os.path.abspath(args.project)
    state = read_json(os.path.join(project, "state.json"))
    sources = read_json(os.path.join(project, "sources.json"))
    errors = validate_sources(sources) + validate_state(state, sources)
    if errors:
        raise StateError("Invalid project state:\n  - " + "\n  - ".join(errors))
    print("ok: state.json and sources.json are valid (%d sources, %d objections)."
          % (len(sources["sources"]), len(state["objections"])))


def split_list(text):
    return [item.strip() for item in re.split(r"[;\n]", text) if item.strip()]


def cmd_set_intake(args):
    project = project_path(args.project)
    with Lock(project):
        state = load(project)
        founder, idea = state["founder"], state["idea"]
        if args.country is not None:
            founder["country"] = args.country.strip()
        if args.capital_usd is not None:
            founder["capital_usd"] = args.capital_usd
        if args.hours_per_week is not None:
            founder["hours_per_week"] = args.hours_per_week
        if args.skills is not None:
            founder["skills"] = split_list(args.skills)
        if args.team is not None:
            founder["team"] = split_list(args.team)
        if args.one_liner is not None:
            idea["one_liner"] = args.one_liner.strip()
        if args.type is not None:
            idea["type"] = args.type
        save(project, state)
    print("ok: intake fields saved.")


def add_source(sources, url, title, publisher, published, retrieved, stage, added_by):
    norm = normalise_url(url)
    for src in sources["sources"]:
        if normalise_url(src["url"]) == norm:
            return src["id"], False
    for label, value in (("title", title), ("publisher", publisher)):
        if not isinstance(value, str) or not value.strip():
            raise StateError("Source %s needs a %s." % (url, label))
    numbers = [int(s["id"][1:]) for s in sources["sources"]]
    sid = "S%d" % (max(numbers) + 1 if numbers else 1)
    sources["sources"].append({
        "id": sid, "url": url.strip(), "title": title.strip(), "publisher": publisher.strip(),
        "published": published or None, "retrieved": retrieved or today(),
        "stage": stage, "added_by": added_by,
    })
    return sid, True


def cmd_add_source(args):
    project = project_path(args.project)
    with Lock(project):
        state, sources = load(project), load_sources(project)
        sid, created = add_source(sources, args.url, args.title, args.publisher,
                                  args.published, args.retrieved, args.stage, args.by)
        save(project, state, sources)
    print(json.dumps({"id": sid, "new": created}))


def cmd_merge_sources(args):
    """Give ledger ids to a subagent's new sources and rewrite its citations.

    Subagents that read the web have no shell. They cite new sources as [N1],
    [N2] and write them to a pending JSON file. This command moves them into
    sources.json with stable ids and rewrites [N1] -> [S7] in the documents.
    """
    project = project_path(args.project)
    pending_path = os.path.abspath(args.pending)
    pending = read_json(pending_path)
    if not isinstance(pending, dict):
        raise StateError("%s must be an object that maps N1, N2... to source records." % pending_path)
    with Lock(project):
        state, sources = load(project), load_sources(project)
        mapping = {}
        for key in sorted(pending, key=lambda k: (len(k), k)):
            rec = pending[key]
            if not re.match(r"^N[1-9][0-9]*$", key) or not isinstance(rec, dict):
                raise StateError("Bad entry %r in %s. Keys look like N1; values are objects." % (key, pending_path))
            # Check the dates here, before any document is rewritten, so a bad
            # entry cannot leave documents citing ids the ledger does not hold.
            published, retrieved = rec.get("published"), rec.get("retrieved")
            if published is not None and not (isinstance(published, str) and DATE_RE.match(published)):
                raise StateError("%s.published in %s is %r. Use YYYY, YYYY-MM or YYYY-MM-DD, or null when "
                                 "the page shows no date. Fix the pending file and run this command again; "
                                 "nothing was changed." % (key, pending_path, published))
            if retrieved is not None and not (isinstance(retrieved, str)
                                              and re.match(r"^\d{4}-\d{2}-\d{2}$", retrieved)):
                raise StateError("%s.retrieved in %s is %r. Use YYYY-MM-DD. Fix the pending file and run "
                                 "this command again; nothing was changed." % (key, pending_path, retrieved))
            sid, _ = add_source(sources, rec.get("url", ""), rec.get("title"), rec.get("publisher"),
                                rec.get("published"), rec.get("retrieved"), args.stage, args.by)
            mapping[key] = sid
        # Read and rewrite in memory first. A missing document, or a ledger
        # that does not validate, stops here with nothing changed on disk.
        rewritten = []
        for doc in args.rewrite or []:
            doc_path = os.path.abspath(doc)
            try:
                with open(doc_path, "r", encoding="utf-8") as fh:
                    text = fh.read()
            except OSError as exc:
                raise StateError("Cannot read %s (%s). Nothing was changed." % (doc_path, exc.strerror))
            for key in sorted(mapping, key=len, reverse=True):
                text = text.replace("[%s]" % key, "[%s]" % mapping[key])
                text = text.replace('"%s"' % key, '"%s"' % mapping[key])
            rewritten.append((doc_path, text))
        # Ledger first: if the run dies between the two, running the command
        # again finds the same urls and gives the same ids.
        save(project, state, sources)
        for doc_path, text in rewritten:
            write_text(doc_path, text)
    os.replace(pending_path, pending_path + ".merged")
    print(json.dumps({"mapping": mapping, "total_sources": len(sources["sources"])}))


def require_stage(stage):
    if stage not in STAGE_IDS:
        raise StateError("Unknown stage %r. Stages: %s." % (stage, ", ".join(STAGE_IDS)))


def earlier_blocker(state, stage):
    for sid in STAGE_IDS[:STAGE_IDS.index(stage)]:
        if state["stages"][sid]["status"] not in ("passed", "skipped"):
            return sid
    return None


def cmd_stage(args):
    """Start or skip a stage. Other status changes happen through
    record-critic and gate, so the loop order cannot be bypassed."""
    require_stage(args.stage)
    project = project_path(args.project)
    with Lock(project):
        state = load(project)
        rec = state["stages"][args.stage]
        if state["verdict"] in ("killed", "refused", "rework"):
            raise StateError("The run has verdict `%s`. No stage can start." % state["verdict"])
        blocker = earlier_blocker(state, args.stage)
        if blocker:
            raise StateError("Stage %s cannot start: earlier stage %s is `%s`. Finish it first."
                             % (args.stage, blocker, state["stages"][blocker]["status"]))
        if args.status == "in_progress":
            if rec["status"] not in ("pending", "in_progress"):
                raise StateError("Stage %s is `%s`; it cannot go back to in_progress here. "
                                 "Use `gate --decision revise` to reopen it." % (args.stage, rec["status"]))
            rec["status"] = "in_progress"
        else:  # skipped
            if args.stage in UNSKIPPABLE:
                raise StateError("Stage %s can never be skipped." % args.stage)
            if rec["status"] != "pending":
                raise StateError("Only a pending stage can be skipped (%s is `%s`)." % (args.stage, rec["status"]))
            if not args.note:
                raise StateError("Skipping needs --note with the founder's reason.")
            rec["status"] = "skipped"
            rec["gate"] = {"decision": None, "at": now_iso(), "note": args.note}
        save(project, state)
    print("ok: stage %s is %s." % (args.stage, args.status))


def lint_stage(project, stage, sources):
    """Programmatic gate on citations. Returns a list of problems."""
    problems = []
    ledger = {s["id"] for s in sources["sources"]}
    folder = os.path.join(project, "%s-%s" % (STAGE_NUM[stage], stage))
    files = []
    for root, _, names in os.walk(folder):
        for name in names:
            if name.lower().endswith(LINT_EXTENSIONS) and not name.endswith(".merged"):
                files.append(os.path.join(root, name))
    if not os.path.isfile(os.path.join(project, STAGE_PRIMARY[stage])):
        problems.append("Stage output %s is missing." % STAGE_PRIMARY[stage])
    for path in sorted(files):
        rel = os.path.relpath(path, project)
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        for sid in sorted(set(CITE_RE.findall(text)) - ledger, key=lambda s: int(s[1:])):
            problems.append("%s cites [%s], which is not in sources.json." % (rel, sid))
        leftover = sorted(set(PENDING_CITE_RE.findall(text)))
        if leftover:
            problems.append("%s still has unmerged citations: %s. Run merge-sources."
                            % (rel, ", ".join("[%s]" % k for k in leftover)))
    if not os.path.isfile(review_path(project, stage, "factcheck")):
        problems.append("Fact-check report %s is missing."
                        % os.path.relpath(review_path(project, stage, "factcheck"), project))
    return problems


def cmd_check(args):
    """Citation lint, then mark the fact-check as applied for this round."""
    require_stage(args.stage)
    project = project_path(args.project)
    with Lock(project):
        state, sources = load(project), load_sources(project)
        rec = state["stages"][args.stage]
        if rec["status"] != "in_progress":
            raise StateError("Stage %s is `%s`, not in_progress." % (args.stage, rec["status"]))
        problems = lint_stage(project, args.stage, sources)
        round_no = rec["rounds"] + 1
        report = review_path(project, args.stage, "factcheck")
        if round_no > 1 and os.path.isfile(report):
            with open(report, "r", encoding="utf-8", errors="replace") as fh:
                if not re.search(r"^##\s+Round\s+%d\b" % round_no, fh.read(), re.M | re.I):
                    problems.append("%s has no `## Round %d` section, so the changes have not been fact-checked. "
                                    "Run the fact-checker for round %d." % (os.path.relpath(report, project), round_no, round_no))
        if problems:
            raise StateError("Check failed for %s:\n  - %s" % (args.stage, "\n  - ".join(problems)))
        rec["factcheck_round"] = rec["rounds"] + 1
        save(project, state, sources)
    print("ok: citations resolve and fact-check round %d is recorded. Next step: critic."
          % rec["factcheck_round"])


def parse_critic(path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            head = fh.read(4000)
    except FileNotFoundError:
        raise StateError("Critic report not found: %s" % path)
    verdict = re.search(r"^verdict:\s*(pass|fail)\s*$", head, re.M)
    score = re.search(r"^score:\s*([01](?:\.\d+)?)\s*$", head, re.M)
    if not verdict or not score:
        raise StateError(
            "%s must start with two header lines, exactly like:\n  verdict: pass\n  score: 0.86\n"
            "(verdict is pass or fail; score is between 0 and 1)." % path)
    value = float(score.group(1))
    if not 0 <= value <= 1:
        raise StateError("Critic score in %s must be between 0 and 1." % path)
    return verdict.group(1) == "pass", round(value, 2)


def cmd_record_critic(args):
    """Read the critic's report for the next round and record its verdict."""
    require_stage(args.stage)
    project = project_path(args.project)
    with Lock(project):
        state = load(project)
        rec = state["stages"][args.stage]
        if rec["status"] != "in_progress":
            raise StateError("Stage %s is `%s`, not in_progress." % (args.stage, rec["status"]))
        if rec["rounds"] >= MAX_ROUNDS:
            raise StateError("Stage %s already used all %d critic rounds." % (args.stage, MAX_ROUNDS))
        round_no = rec["rounds"] + 1
        if rec["factcheck_round"] < round_no:
            raise StateError("Fact-check has not been applied for round %d. Run the fact-checker, "
                             "fix the output, then run `check` before the critic." % round_no)
        passed, score = parse_critic(review_path(project, args.stage, "critic", round_no))
        rec.update(rounds=round_no, critic_score=score, critic_pass=passed)
        if passed or round_no == MAX_ROUNDS:
            rec["status"] = "awaiting_gate"
        save(project, state)
    if passed:
        outcome = "passed. Stage is awaiting the founder's gate decision."
    elif round_no == MAX_ROUNDS:
        outcome = ("failed for the last time. Stop revising. Stage is awaiting the gate: tell the "
                   "founder exactly what is still weak.")
    else:
        outcome = "failed. Revise, fact-check the changes, run `check`, then run the critic again."
    print("ok: critic round %d of %d scored %.2f and %s" % (round_no, MAX_ROUNDS, score, outcome))


def cmd_gate(args):
    require_stage(args.stage)
    project = project_path(args.project)
    with Lock(project):
        state = load(project)
        rec = state["stages"][args.stage]
        decision = args.decision
        if rec["status"] != "awaiting_gate":
            raise StateError("Stage %s is `%s`. A gate decision is only possible when it is awaiting_gate, "
                             "which happens after the fact-check and the critic have run."
                             % (args.stage, rec["status"]))
        if decision == "rework" and args.stage != "devils-advocate":
            raise StateError("`rework` is only a decision at the devils-advocate gate. Use `revise` here.")
        if decision in ("revise", "stop", "rework", "kill") and not args.note:
            raise StateError("Decision `%s` needs --note with the founder's words." % decision)
        is_da = args.stage == "devils-advocate"
        if decision == "pass" and is_da:
            value = state["recommendation"]["value"]
            if value is None:
                raise StateError("The devil's advocate has not given a recommendation yet. "
                                 "Run the answer rounds and `objections-judge` first.")
            if value == "refuse":
                raise StateError("The devil's advocate refused this idea. This gate cannot be passed.")
            never_answered = [o["id"] for o in state["objections"] if o["status"] == "open"]
            if never_answered:
                raise StateError("The founder has not answered: %s. Every objection needs an answer, "
                                 "even if the answer is to concede it." % ", ".join(never_answered))
            state["verdict"] = "proceed" if value == "proceed" else "proceed_against_advice"
        rec["gate"] = {"decision": decision, "at": now_iso(), "note": args.note}
        if decision == "pass":
            rec["status"] = "passed"
        elif decision == "revise":
            archive_reviews(project, args.stage)
            if is_da and state["objections"]:
                # The case will be argued again, so its old objections and
                # advice must not be mixed with the new ones.
                target = os.path.join(project, "reviews", "archive", _dt.datetime.now().strftime("%Y%m%d-%H%M%S"))
                os.makedirs(target, exist_ok=True)
                write_json(os.path.join(target, "objections.json"),
                           {"objections": state["objections"], "recommendation": state["recommendation"]})
                state["objections"] = []
                state["recommendation"] = {"value": None, "reason": None, "would_change_mind": []}
            rec.update(status="in_progress", rounds=0, factcheck_round=0, critic_score=None, critic_pass=None)
        elif decision == "kill":
            rec["status"] = "killed"
            state["verdict"] = "killed"
        elif decision == "rework":
            rec["status"] = "killed"
            state["verdict"] = "rework"
        # `stop` pauses: the stage stays awaiting_gate so the run can resume.
        save(project, state)
    print("ok: gate decision `%s` recorded for %s. Verdict is `%s`." % (decision, args.stage, state["verdict"]))


def archive_reviews(project, stage):
    stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    prefix = "%s-%s." % (STAGE_NUM[stage], stage)
    reviews = os.path.join(project, "reviews")
    moved = [n for n in os.listdir(reviews) if n.startswith(prefix)]
    if moved:
        target = os.path.join(reviews, "archive", stamp)
        os.makedirs(target, exist_ok=True)
        for name in moved:
            shutil.move(os.path.join(reviews, name), os.path.join(target, name))


def cmd_refuse(args):
    project = project_path(args.project)
    with Lock(project):
        state = load(project)
        nxt = next_step(project, state)
        if nxt["stage"]:
            state["stages"][nxt["stage"]]["status"] = "killed"
            state["stages"][nxt["stage"]]["gate"] = {"decision": None, "at": now_iso(), "note": args.reason}
        state["verdict"] = "refused"
        state["recommendation"] = {"value": "refuse", "reason": args.reason, "would_change_mind": []}
        save(project, state)
    print("ok: run refused. Reason recorded.")


def cmd_rework(args):
    """Archive stages 0 to 2 and start again from intake with a changed idea."""
    project = project_path(args.project)
    with Lock(project):
        state = load(project)
        if state["verdict"] != "rework":
            raise StateError("`rework` only applies after the founder chose rework at the devils-advocate gate.")
        stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        target = os.path.join(project, "archive", stamp)
        os.makedirs(target, exist_ok=True)
        write_json(os.path.join(target, "state.json"), state)
        for sub in ("00-intake", "01-market-research", "02-devils-advocate", "reviews", "research"):
            src = os.path.join(project, sub)
            if os.path.isdir(src):
                shutil.move(src, os.path.join(target, sub))
        for sub in STAGE_SUBDIRS:
            os.makedirs(os.path.join(project, sub), exist_ok=True)
        for sid in STAGE_IDS:
            state["stages"][sid] = new_stage_record()
        state["objections"] = []
        state["recommendation"] = {"value": None, "reason": None, "would_change_mind": []}
        state["verdict"] = "undecided"
        state["reworks"] += 1
        save(project, state)
    print(json.dumps({"archived_to": target, "reworks": state["reworks"]}))


def cmd_objections_add(args):
    project = project_path(args.project)
    data = read_json(os.path.abspath(args.file))
    items = data.get("objections") if isinstance(data, dict) else None
    if not isinstance(items, list) or not items:
        raise StateError("%s must be an object with a non-empty `objections` list." % args.file)
    with Lock(project):
        state = load(project)
        numbers = [int(o["id"][1:]) for o in state["objections"]]
        next_no = max(numbers) + 1 if numbers else 1
        added = []
        for item in items:
            if not isinstance(item, dict):
                raise StateError("Each objection must be an object with text, kind, severity and evidence.")
            state["objections"].append({
                "id": "O%d" % next_no, "text": item.get("text"), "kind": item.get("kind"),
                "evidence": item.get("evidence", []), "severity": item.get("severity"),
                "status": "open", "founder_answer": None, "rebuttal": None,
                "closing_reason": None, "rounds": 0,
            })
            added.append("O%d" % next_no)
            next_no += 1
        save(project, state)
    print(json.dumps({"added": added}))


def find_objection(state, oid):
    for obj in state["objections"]:
        if obj["id"] == oid:
            return obj
    raise StateError("No objection with id %s." % oid)


def cmd_objections_answer(args):
    """Record the founder's answers for one round. File: {"O1": "answer", ...}"""
    project = project_path(args.project)
    answers = read_json(os.path.abspath(args.file))
    if not isinstance(answers, dict) or not answers:
        raise StateError("%s must map objection ids to the founder's answers." % args.file)
    with Lock(project):
        state = load(project)
        for oid, text in answers.items():
            obj = find_objection(state, oid)
            if not isinstance(text, str) or not text.strip():
                raise StateError("Answer for %s is empty. If the founder has no answer, write %r." % (oid, NO_ANSWER))
            if obj["status"] == "closed":
                raise StateError("%s is already closed." % oid)
            if obj["rounds"] >= MAX_ROUNDS:
                raise StateError("%s has used all %d answer rounds. It stays as it is." % (oid, MAX_ROUNDS))
            obj.update(founder_answer=text.strip(), status="answered", rebuttal=None, rounds=obj["rounds"] + 1)
        save(project, state)
    print("ok: %d answer(s) recorded. Next: the devil's advocate judges them." % len(answers))


def cmd_objections_judge(args):
    """Apply the devil's advocate's judgement of the answers.

    File: {"judgements": [{"id", "status", "closing_reason", "rebuttal"}],
           "recommendation": {"value", "reason", "would_change_mind"}}
    """
    project = project_path(args.project)
    data = read_json(os.path.abspath(args.file))
    if not isinstance(data, dict) or not isinstance(data.get("judgements"), list):
        raise StateError("%s must be an object with a `judgements` list." % args.file)
    with Lock(project):
        state = load(project)
        for item in data["judgements"]:
            obj = find_objection(state, item.get("id"))
            status = item.get("status")
            if obj["founder_answer"] is None:
                raise StateError("%s has not been put to the founder yet, so it cannot be judged. Record an answer "
                                 "first (%r if they have none)." % (obj["id"], NO_ANSWER))
            if status not in ("answered", "closed", "conceded"):
                raise StateError("Judgement for %s must set status to answered, closed or conceded." % obj["id"])
            if status == "answered" and not (isinstance(item.get("rebuttal"), str) and len(item["rebuttal"].strip()) >= 20):
                raise StateError("%s stays open, so the judgement must say why in `rebuttal` "
                                 "(what is missing from the founder's answer)." % obj["id"])
            obj.update(status=status,
                       closing_reason=item.get("closing_reason") if status != "answered" else None,
                       rebuttal=item.get("rebuttal") if status == "answered" else None)
        rec = data.get("recommendation")
        if rec is not None:
            if not isinstance(rec, dict) or rec.get("value") not in RECOMMENDATIONS:
                raise StateError("recommendation.value must be one of: %s." % ", ".join(RECOMMENDATIONS))
            if not (isinstance(rec.get("reason"), str) and rec["reason"].strip()):
                raise StateError("recommendation.reason is required.")
            change = rec.get("would_change_mind") or []
            if rec["value"] in ("kill", "rework") and not change:
                raise StateError("A `%s` recommendation must list what would change it "
                                 "in `would_change_mind`." % rec["value"])
            state["recommendation"] = {"value": rec["value"], "reason": rec["reason"].strip(),
                                       "would_change_mind": list(change)}
        save(project, state)
    print("ok: judgements recorded. Recommendation: %s." % state["recommendation"]["value"])


def cmd_render(args):
    project = project_path(args.project)
    state, sources = load(project), load_sources(project)
    render(project, state, sources)
    print("ok: README.md and 02-devils-advocate/objections.md rebuilt.")


def cmd_next(args):
    project = project_path(args.project)
    print(json.dumps(next_step(project, load(project)), indent=2))


def cmd_hook(_args):
    """PostToolUse hook. Validates state files right after a Write or Edit.

    Exit 2 shows the message to Claude. Any other problem exits 0: a hook
    must never get in the way of unrelated work.
    """
    try:
        payload = json.load(sys.stdin)
        path = (payload.get("tool_input") or {}).get("file_path") or ""
        if os.path.basename(path) not in ("state.json", "sources.json"):
            return 0
        project = os.path.dirname(os.path.abspath(path))
        if os.path.basename(os.path.dirname(project)) != "accelerator":
            return 0
        state = read_json(os.path.join(project, "state.json"))
        sources = read_json(os.path.join(project, "sources.json"))
        errors = validate_sources(sources) + validate_state(state, sources)
    except StateError as exc:
        errors = [str(exc)]
    except Exception:  # noqa: BLE001
        return 0
    if errors:
        sys.stderr.write(
            "Accelerator state check failed after this edit. Do not edit state.json or sources.json "
            "by hand: use the state tool. Problems:\n  - " + "\n  - ".join(errors) + "\n")
        return 2
    return 0


# ---------------------------------------------------------------- self-test

def self_test():
    checks = []

    def check(name, condition):
        checks.append(name)
        if not condition:
            raise AssertionError("self-test failed: " + name)

    def fails(name, func, *fargs):
        try:
            func(*fargs)
        except StateError:
            checks.append(name)
            return
        raise AssertionError("self-test failed (no error raised): " + name)

    def ns(**kwargs):
        return argparse.Namespace(**kwargs)

    def quiet(func, *fargs):
        saved = sys.stdout
        sys.stdout = open(os.devnull, "w")
        try:
            return func(*fargs)
        finally:
            sys.stdout.close()
            sys.stdout = saved

    base = tempfile.mkdtemp(prefix="accelerator-selftest-")
    try:
        check("slugify", slugify("A Marketing Agency, in Beirut!") == "a-marketing-agency-in-beirut")
        check("url normalise", normalise_url("HTTPS://Example.com/a/?utm_source=x&b=1#frag")
              == "https://example.com/a?b=1")

        quiet(cmd_init, ns(base_dir=base, slug="test-idea", one_liner="A test idea", type="service"))
        project = os.path.join(base, "accelerator", "test-idea")
        check("init creates state", os.path.isfile(os.path.join(project, "state.json")))
        check("init creates dashboard", os.path.isfile(os.path.join(project, "README.md")))
        check("next starts at intake scout", next_step(project, load(project))["step"] == "scout")

        quiet(cmd_set_intake, ns(project=project, country="Lebanon", capital_usd=5000.0, hours_per_week=20.0,
                                 skills="design; sales", team="solo", one_liner=None, type=None))
        check("set-intake", load(project)["founder"]["skills"] == ["design", "sales"])
        fails("negative capital rejected", cmd_set_intake,
              ns(project=project, country=None, capital_usd=-1.0, hours_per_week=None, skills=None,
                 team=None, one_liner=None, type=None))

        fails("later stage cannot start early", cmd_stage,
              ns(project=project, stage="positioning", status="in_progress", note=None))
        fails("devils-advocate cannot be skipped", cmd_stage,
              ns(project=project, stage="devils-advocate", status="skipped", note="no"))

        def run_stage(stage, critic_lines, expect_rounds):
            quiet(cmd_stage, ns(project=project, stage=stage, status="in_progress", note=None))
            write_text(os.path.join(project, "research", "freshness", stage + ".md"), "# Freshness\n")
            write_text(os.path.join(project, STAGE_PRIMARY[stage]), "Claim one [N1]. Claim two [N2].\n")
            pending = os.path.join(project, "%s-%s" % (STAGE_NUM[stage], stage), "new.sources.json")
            write_json(pending, {
                "N1": {"url": "https://example.org/%s/a" % stage, "title": "A", "publisher": "Example",
                       "published": "2026-05", "retrieved": "2026-12-01"},
                "N2": {"url": "https://example.org/shared", "title": "B", "publisher": "Example"},
            })
            fails("record-critic before fact-check (%s)" % stage, cmd_record_critic,
                  ns(project=project, stage=stage))
            fails("check with unmerged citations (%s)" % stage, cmd_check, ns(project=project, stage=stage))
            quiet(cmd_merge_sources, ns(project=project, pending=pending, stage=stage, by="self-test",
                                        rewrite=[os.path.join(project, STAGE_PRIMARY[stage])]))
            fails("check without fact-check report (%s)" % stage, cmd_check, ns(project=project, stage=stage))
            write_text(review_path(project, stage, "factcheck"), "# Fact-check\n\n## Round 1\n")
            for i, line in enumerate(critic_lines, start=1):
                if i > 1:
                    fails("round %d needs its own fact-check (%s)" % (i, stage), cmd_check,
                          ns(project=project, stage=stage))
                    with open(review_path(project, stage, "factcheck"), "a", encoding="utf-8") as fh:
                        fh.write("\n## Round %d\n" % i)
                quiet(cmd_check, ns(project=project, stage=stage))
                write_text(review_path(project, stage, "critic", i), "# Critic\n%s\n" % line)
                quiet(cmd_record_critic, ns(project=project, stage=stage))
            check("rounds recorded (%s)" % stage, load(project)["stages"][stage]["rounds"] == expect_rounds)

        fails("gate before reviews", cmd_gate, ns(project=project, stage="intake", decision="pass", note=None))
        run_stage("intake", ["verdict: fail\nscore: 0.5", "verdict: pass\nscore: 0.9"], 2)
        with open(os.path.join(project, STAGE_PRIMARY["intake"]), encoding="utf-8") as fh:
            check("citations rewritten", fh.read() == "Claim one [S1]. Claim two [S2].\n")
        check("awaiting gate after pass", load(project)["stages"]["intake"]["status"] == "awaiting_gate")
        check("next says gate", next_step(project, load(project))["step"] == "gate")
        quiet(cmd_gate, ns(project=project, stage="intake", decision="revise", note="Wrong price."))
        nxt = next_step(project, load(project))
        check("a gate revision resumes at revise, not fact-check", nxt["step"] == "revise" and nxt["round"] == 1)
        write_text(review_path(project, "intake", "factcheck"), "# Fact-check\n\n## Round 1\n")
        quiet(cmd_check, ns(project=project, stage="intake"))
        check("then the critic", next_step(project, load(project))["step"] == "critic")
        write_text(review_path(project, "intake", "critic", 1), "# Critic\nverdict: pass\nscore: 0.9\n")
        quiet(cmd_record_critic, ns(project=project, stage="intake"))
        quiet(cmd_gate, ns(project=project, stage="intake", decision="pass", note=None))

        good = os.path.join(project, "research", "freshness", "atomic.md")
        atomic = os.path.join(project, "research", "freshness", "atomic.sources.json")
        write_text(good, "Claim [N1].\n")
        write_json(atomic, {"N1": {"url": "https://example.org/atomic", "title": "D", "publisher": "Example"}})
        before = len(load_sources(project)["sources"])
        fails("merge-sources stops when a document is missing", cmd_merge_sources,
              ns(project=project, pending=atomic, stage="intake", by="self-test", rewrite=[good, good + ".gone"]))
        with open(good, encoding="utf-8") as fh:
            check("and changes nothing", fh.read() == "Claim [N1].\n" and len(load_sources(project)["sources"]) == before)
        os.remove(good)
        os.remove(atomic)

        doc = os.path.join(project, "research", "freshness", "bad-date.md")
        bad_pending = os.path.join(project, "research", "freshness", "bad-date.sources.json")
        write_text(doc, "Claim [N1].\n")
        write_json(bad_pending, {"N1": {"url": "https://example.org/bad-date", "title": "C",
                                        "publisher": "Example", "published": "undated; footer says 2026"}})
        fails("merge-sources rejects a published value that is not a date", cmd_merge_sources,
              ns(project=project, pending=bad_pending, stage="intake", by="self-test", rewrite=[doc]))
        with open(doc, encoding="utf-8") as fh:
            check("a rejected merge leaves the document untouched", fh.read() == "Claim [N1].\n")
        os.remove(doc)
        os.remove(bad_pending)

        run_stage("market-research", ["verdict: fail\nscore: 0.4"] * 3, 3)
        state = load(project)
        check("three failed rounds still reach the gate",
              state["stages"]["market-research"]["status"] == "awaiting_gate"
              and state["stages"]["market-research"]["critic_pass"] is False)
        check("shared url keeps one id", len(load_sources(project)["sources"]) == 3)
        quiet(cmd_gate, ns(project=project, stage="market-research", decision="pass", note=None))

        run_stage("devils-advocate", ["verdict: pass\nscore: 1"], 1)
        obj_file = os.path.join(project, "02-devils-advocate", "objections.pending.json")
        write_json(obj_file, {"objections": [
            {"text": "A funded competitor already sells this to the same customers.", "kind": "competitor",
             "severity": "fatal", "evidence": ["S1"]},
            {"text": "At the stated price each sale loses money after delivery cost.", "kind": "unit_economics",
             "severity": "major", "evidence": []},
        ]})
        quiet(cmd_objections_add, ns(project=project, file=obj_file))
        check("objections mirrored", "O2" in open(os.path.join(project, "02-devils-advocate", "objections.md"),
                                                 encoding="utf-8").read())
        bad = os.path.join(project, "02-devils-advocate", "bad.json")
        write_json(bad, {"objections": [{"text": "This objection cites nothing at all, which is not allowed.",
                                         "kind": "competitor", "severity": "minor", "evidence": []}]})
        fails("sourceless competitor objection rejected", cmd_objections_add, ns(project=project, file=bad))
        fails("gate needs a recommendation", cmd_gate,
              ns(project=project, stage="devils-advocate", decision="pass", note=None))

        judge = os.path.join(project, "02-devils-advocate", "judgement.pending.json")
        write_json(judge, {"judgements": [{"id": "O1", "status": "closed",
                                           "closing_reason": "Founder showed three signed pilot contracts."}]})
        fails("cannot close an unanswered objection", cmd_objections_judge, ns(project=project, file=judge))
        write_json(judge, {"judgements": [{"id": "O1", "status": "answered",
                                           "rebuttal": "The founder has not been asked about this yet."}]})
        fails("cannot judge an objection nobody was asked", cmd_objections_judge, ns(project=project, file=judge))
        answers = os.path.join(project, "02-devils-advocate", "answers-r1.json")
        write_json(answers, {"O1": "We will work hard and be better.", "O2": NO_ANSWER})
        quiet(cmd_objections_answer, ns(project=project, file=answers))
        write_json(judge, {"judgements": [
            {"id": "O1", "status": "answered", "rebuttal": "No named difference, no customer evidence, no number."},
            {"id": "O2", "status": "answered", "rebuttal": "The founder file has no answer for this objection."}],
            "recommendation": {"value": "proceed", "reason": "Looks fine.", "would_change_mind": []}})
        fails("yes-man guard blocks proceed with a fatal objection open", cmd_objections_judge,
              ns(project=project, file=judge))
        write_json(judge, {"judgements": [
            {"id": "O1", "status": "answered", "rebuttal": "No named difference, no customer evidence, no number."},
            {"id": "O2", "status": "answered", "rebuttal": "The founder file has no answer for this objection."}],
            "recommendation": {"value": "kill", "reason": "A fatal objection has no answer.",
                               "would_change_mind": ["Ten paying customers the competitor cannot serve."]}})
        quiet(cmd_objections_judge, ns(project=project, file=judge))
        check("kill recommendation stored", load(project)["recommendation"]["value"] == "kill")

        snapshot = {n: read_json(os.path.join(project, n)) for n in ("state.json", "sources.json")}
        shutil.copytree(os.path.join(project, "reviews"), os.path.join(base, "reviews-copy"))
        quiet(cmd_gate, ns(project=project, stage="devils-advocate", decision="revise", note="You missed a rival."))
        state = load(project)
        check("revising stage 2 clears the old objections", state["objections"] == [] and state["recommendation"]["value"] is None)
        kept = [n for _, _, names in os.walk(os.path.join(project, "reviews", "archive")) for n in names]
        check("and keeps a copy", "objections.json" in kept)
        shutil.rmtree(os.path.join(project, "reviews"))
        shutil.move(os.path.join(base, "reviews-copy"), os.path.join(project, "reviews"))
        for n, data in snapshot.items():
            write_json(os.path.join(project, n), data)

        quiet(cmd_gate, ns(project=project, stage="devils-advocate", decision="rework", note="New customer."))
        dash = open(os.path.join(project, "README.md"), encoding="utf-8").read()
        check("dashboard does not call a rework killed", "| to rework |" in dash and "| killed |" not in dash)
        for n, data in snapshot.items():
            write_json(os.path.join(project, n), data)

        quiet(cmd_gate, ns(project=project, stage="devils-advocate", decision="pass", note="I accept the risk."))
        state = load(project)
        check("override is recorded honestly", state["verdict"] == "proceed_against_advice")
        quiet(cmd_stage, ns(project=project, stage="positioning", status="in_progress", note=None))
        check("later stage starts after the gate", load(project)["stages"]["positioning"]["status"] == "in_progress")

        state = load(project)
        state["stages"]["positioning"]["status"] = "bogus"
        check("validator catches bad status", bool(validate_state(state, load_sources(project))))
        state = load(project)
        state["objections"][0]["evidence"] = ["S99"]
        check("validator catches unknown source", bool(validate_state(state, load_sources(project))))

        dash = open(os.path.join(project, "README.md"), encoding="utf-8").read()
        check("dashboard shows the override", "against the devil's advocate" in dash)
        check("no em dash in rendered files", "\u2014" not in dash)
        quiet(cmd_validate, ns(project=project))
        checks.append("final state validates")
    finally:
        shutil.rmtree(base, ignore_errors=True)
    print("self-test: %d checks passed" % len(checks))
    return 0


# --------------------------------------------------------------------- main

def build_parser():
    parser = argparse.ArgumentParser(
        prog="state.py", description="Accelerator Agent state tool. Owns every write to a project's state.")
    parser.add_argument("--self-test", action="store_true", help="Run the built-in tests and exit.")
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("slug", help="Print the folder slug for an idea.")
    p.add_argument("text")
    p.set_defaults(func=cmd_slug)

    p = sub.add_parser("init", help="Create accelerator/<slug>/ under a base folder.")
    p.add_argument("base_dir", help="The founder's working folder, usually `.`")
    p.add_argument("--one-liner", required=True, help="The idea in one sentence.")
    p.add_argument("--type", required=True, choices=IDEA_TYPES)
    p.add_argument("--slug", help="Folder name. Default: made from the one-liner.")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("validate", help="Check state.json and sources.json against the schema.")
    p.add_argument("project")
    p.set_defaults(func=cmd_validate)

    p = sub.add_parser("set-intake", help="Save the founder's intake answers.")
    p.add_argument("project")
    p.add_argument("--country")
    p.add_argument("--capital-usd", type=float)
    p.add_argument("--hours-per-week", type=float)
    p.add_argument("--skills", help="Items separated by semicolons.")
    p.add_argument("--team", help="Items separated by semicolons. Use `solo` for a solo founder.")
    p.add_argument("--one-liner")
    p.add_argument("--type", choices=IDEA_TYPES)
    p.set_defaults(func=cmd_set_intake)

    p = sub.add_parser("add-source", help="Add one source to the ledger and print its id.")
    p.add_argument("project")
    p.add_argument("--url", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--publisher", required=True)
    p.add_argument("--published", help="YYYY, YYYY-MM or YYYY-MM-DD.")
    p.add_argument("--retrieved", help="YYYY-MM-DD. Default: today.")
    p.add_argument("--stage", required=True, choices=STAGE_IDS)
    p.add_argument("--by", required=True, help="Who found it, for example scout.")
    p.set_defaults(func=cmd_add_source)

    p = sub.add_parser("merge-sources", help="Move a subagent's pending sources into the ledger "
                                             "and rewrite [N1] citations to ledger ids.")
    p.add_argument("project")
    p.add_argument("--pending", required=True, help="JSON file that maps N1, N2... to source records.")
    p.add_argument("--rewrite", action="append", help="A document to rewrite. Repeat for several.")
    p.add_argument("--stage", required=True, choices=STAGE_IDS)
    p.add_argument("--by", required=True)
    p.set_defaults(func=cmd_merge_sources)

    p = sub.add_parser("stage", help="Start a stage, or skip one the founder does not want.")
    p.add_argument("project")
    p.add_argument("stage")
    p.add_argument("--status", required=True, choices=("in_progress", "skipped"))
    p.add_argument("--note")
    p.set_defaults(func=cmd_stage)

    p = sub.add_parser("check", help="Citation lint. Marks the fact-check as applied for this round.")
    p.add_argument("project")
    p.add_argument("stage")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("record-critic", help="Read the critic's report and record its verdict.")
    p.add_argument("project")
    p.add_argument("stage")
    p.set_defaults(func=cmd_record_critic)

    p = sub.add_parser("gate", help="Record the founder's gate decision.")
    p.add_argument("project")
    p.add_argument("stage")
    p.add_argument("--decision", required=True, choices=GATE_DECISIONS)
    p.add_argument("--note", help="The founder's words. Required unless the decision is pass.")
    p.set_defaults(func=cmd_gate)

    p = sub.add_parser("refuse", help="Stop the run because the idea is illegal or clearly harmful.")
    p.add_argument("project")
    p.add_argument("--reason", required=True)
    p.set_defaults(func=cmd_refuse)

    p = sub.add_parser("rework", help="Archive stages 0 to 2 and start again from intake.")
    p.add_argument("project")
    p.set_defaults(func=cmd_rework)

    p = sub.add_parser("objections-add", help="Add the devil's advocate's objections from a JSON file.")
    p.add_argument("project")
    p.add_argument("--file", required=True)
    p.set_defaults(func=cmd_objections_add)

    p = sub.add_parser("objections-answer", help="Record the founder's answers for one round.")
    p.add_argument("project")
    p.add_argument("--file", required=True)
    p.set_defaults(func=cmd_objections_answer)

    p = sub.add_parser("objections-judge", help="Apply the devil's advocate's judgement of the answers.")
    p.add_argument("project")
    p.add_argument("--file", required=True)
    p.set_defaults(func=cmd_objections_judge)

    p = sub.add_parser("render", help="Rebuild README.md and objections.md from state.")
    p.add_argument("project")
    p.set_defaults(func=cmd_render)

    p = sub.add_parser("next", help="Print the next stage and step as JSON.")
    p.add_argument("project")
    p.set_defaults(func=cmd_next)

    p = sub.add_parser("hook", help="PostToolUse hook entry point. Reads the hook JSON on stdin.")
    p.set_defaults(func=cmd_hook)
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.command:
        parser.print_help()
        return 1
    try:
        result = args.func(args)
    except StateError as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 1
    except (KeyError, TypeError, AttributeError) as exc:
        sys.stderr.write("error: the project files are damaged or from another version (%s: %s). "
                         "Run `state.py validate <project>` to see what is wrong. Nothing was changed.\n"
                         % (type(exc).__name__, exc))
        return 1
    return result or 0


if __name__ == "__main__":
    sys.exit(main())
