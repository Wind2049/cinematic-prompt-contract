"""Deterministic, offline structured cinematic brief validation and compilation."""
import argparse
import json
import os
import re
import stat
import sys
from pathlib import Path

SHOT_FRAMING = {
    "establishing": {"environment"},
    "wide": {"whole-subject", "environment"},
    "full": {"head-to-toe"},
    "medium": {"waist-up"},
    "medium-close": {"chest-up"},
    "close-up": {"face", "detail"},
    "extreme-close-up": {"detail"},
}
ROLE_ATTRIBUTES = {
    "identity": {"face", "hair", "body", "costume"},
    "environment": {"architecture", "terrain", "environment-materials"},
    "prop": {"prop-shape", "prop-function", "prop-surface"},
    "lighting-style": {"illumination", "palette", "rendering"},
    "spatial-layout": {"camera", "blocking", "scale"},
}
DIMENSIONS = {"composition", "performance", "lighting", "materials", "optics", "atmosphere"}
FORBIDDEN = {"text", "logos", "extra-people", "extra-props", "collage", "watermark", "unmotivated-light"}
TOP = {"version", "goal", "story_beat", "confirmed_facts", "allowed_changes", "shot", "references",
       "composition", "performance", "lighting", "materials", "optics", "atmosphere",
       "enhancements", "hard_constraints"}

class ContractError(ValueError):
    pass

def require(condition, message):
    if not condition:
        raise ContractError(message)

def fields(value, expected, context):
    require(isinstance(value, dict), f"{context} must be an object")
    require(set(value) == expected, f"{context}: required exact fields {sorted(expected)}; got {sorted(value)}")

def string(value, context):
    require(isinstance(value, str) and bool(value.strip()), f"{context} must be a nonempty string")
    # CommonMark treats LF, CRLF, and lone CR as line endings. Normalize only
    # for detection; preserve the user's ordinary multiline prose as before.
    # Only the compiler owns section headings. Do not silently discard user text.
    heading_check = value.replace("\r\n", "\n").replace("\r", "\n")
    require(re.search(r"(?m)^[ \t]*#{1,6}(?:[ \t]|$)", heading_check) is None and
            re.search(r"(?m)\n[ \t]*(?:=+|-+)[ \t]*$", heading_check) is None,
            f"{context} contains a Markdown heading; provide plain text instead")
    return value.strip()

def unique_strings(value, context, allow_empty=False):
    require(isinstance(value, list) and (allow_empty or bool(value)), f"{context} must be a list")
    normalized = [string(v, context) for v in value]
    require(len({v.casefold() for v in normalized}) == len(normalized), f"{context} contains duplicates")
    return normalized

def norm(value):
    return " ".join(value.casefold().split())

def ratio(value, context):
    require(isinstance(value, str) and re.fullmatch(r"[1-9]\d{0,2}:[1-9]\d{0,2}", value) is not None,
            f"{context} must be an explicit width:height ratio")
    a, b = map(int, value.split(":"))
    return a, b

def validate(brief):
    fields(brief, TOP, "brief")
    require(type(brief["version"]) is int and brief["version"] == 1, "version must be 1")
    for name in ("goal", "story_beat", "composition", "performance", "lighting", "materials", "optics", "atmosphere"):
        string(brief[name], name)
    unique_strings(brief["confirmed_facts"], "confirmed_facts")
    unique_strings(brief["allowed_changes"], "allowed_changes", allow_empty=True)
    shot = brief["shot"]
    fields(shot, {"scale", "framing", "aspect_ratio", "camera"}, "shot")
    scale = string(shot["scale"], "shot.scale")
    framing = string(shot["framing"], "shot.framing")
    require(scale in SHOT_FRAMING and framing in SHOT_FRAMING[scale],
            f"shot scale/framing conflict: {scale} versus {framing}")
    string(shot["camera"], "shot.camera")
    a, b = ratio(shot["aspect_ratio"], "shot.aspect_ratio")
    hard = brief["hard_constraints"]
    fields(hard, {"aspect_ratio", "must_preserve", "forbid"}, "hard_constraints")
    c, d = ratio(hard["aspect_ratio"], "hard_constraints.aspect_ratio")
    require(a*d == b*c, "shot aspect ratio conflicts with hard constraint")
    preserve = unique_strings(hard["must_preserve"], "hard_constraints.must_preserve")
    facts = {norm(x) for x in brief["confirmed_facts"]}
    require({norm(x) for x in preserve} <= facts, "must_preserve contains an unconfirmed fact")
    changes = {norm(x) for x in brief["allowed_changes"]}
    require(not changes.intersection({norm(x) for x in preserve}), "allowed change conflicts with must_preserve")
    forbid = unique_strings(hard["forbid"], "hard_constraints.forbid", allow_empty=True)
    require(set(forbid) <= FORBIDDEN, "unknown forbidden feature; use the documented vocabulary")
    refs = brief["references"]
    require(isinstance(refs, list), "references must be an explicit list")
    labels, owners = set(), set()
    for j, ref in enumerate(refs):
        context = f"references[{j}]"
        fields(ref, {"label", "subject", "role", "attributes"}, context)
        label = norm(string(ref["label"], context + ".label"))
        subject = norm(string(ref["subject"], context + ".subject"))
        role = string(ref["role"], context + ".role")
        attrs = unique_strings(ref["attributes"], context + ".attributes")
        require(label not in labels, f"duplicate reference label: {label}")
        labels.add(label)
        require(role in ROLE_ATTRIBUTES and set(attrs) <= ROLE_ATTRIBUTES[role],
                f"reference {label} attributes conflict with its role")
        for attr in attrs:
            key = (subject, attr)
            require(key not in owners, f"reference ownership conflict: {subject}/{attr}")
            owners.add(key)
    enhancements = brief["enhancements"]
    require(isinstance(enhancements, list), "enhancements must be a list")
    used_dimensions, used_text = set(), {norm(brief[k]) for k in DIMENSIONS}
    for j, enh in enumerate(enhancements):
        context = f"enhancements[{j}]"
        fields(enh, {"dimension", "detail"}, context)
        key = string(enh["dimension"], context + ".dimension")
        detail = norm(string(enh["detail"], context + ".detail"))
        require(key in DIMENSIONS, f"unknown enhancement dimension: {key}")
        require(key not in used_dimensions, f"duplicate enhancement dimension: {key}")
        require(detail not in used_text, "duplicate enhancement wording")
        used_dimensions.add(key)
        used_text.add(detail)
    return brief

def compile_prompt(brief):
    validate(brief)
    shot = brief["shot"]
    hard = brief["hard_constraints"]
    enhance = {e["dimension"].strip(): e["detail"].strip() for e in brief["enhancements"]}
    dims = [
        ("Composition and spatial relationships", "composition"),
        ("Visible subject and performance", "performance"),
        ("Motivated lighting and color", "lighting"),
        ("Materials and surface response", "materials"),
        ("Optics, focal plane and image integrity", "optics"),
        ("Atmosphere and physical effects", "atmosphere"),
    ]
    refs = [
        f"- {r['label']}: {r['subject']}; {r['role']} only: {', '.join(r['attributes'])}."
        for r in brief["references"]
    ]
    sections = [
        ("Shot objective and story beat", f"{brief['goal'].strip()}\n{brief['story_beat'].strip()}"),
        ("Framing and camera", f"{shot['scale']}; {shot['framing']}; {shot['aspect_ratio']}. {shot['camera'].strip()}"),
        ("Confirmed facts and permitted changes",
         "Confirmed: " + "; ".join(brief["confirmed_facts"]) + ".\nAllowed: " +
         ("; ".join(brief["allowed_changes"]) or "No additional changes specified") + "."),
        ("Reference ownership", "\n".join(refs) + "\nReferences constrain only their listed attributes." if refs
         else "No references declared; do not claim asset attachment."),
    ]
    for title, key in dims:
        body = brief[key].strip()
        if key in enhance:
            body += "\n" + enhance[key]
        sections.append((title, body))
    sections.append(("Hard constraints", f"Aspect ratio: {hard['aspect_ratio']}.\nPreserve: " +
                     "; ".join(hard["must_preserve"]) + ".\nAvoid: " +
                     ("; ".join(hard["forbid"]) or "No additional exclusions specified") + "."))
    return "\n\n".join(f"## {title}\n{body}" for title, body in sections) + "\n"

def unique_json_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key: {key}")
        result[key] = value
    return result

MAX_BRIEF_BYTES = 1_000_000

def read_brief(path):
    # Pre-check rejects obvious special files before opening. A POSIX
    # nonblocking descriptor also prevents a regular-to-FIFO replacement
    # from hanging between this check and open. Validate and read the
    # same descriptor rather than trusting path metadata alone.
    require(stat.S_ISREG(path.stat().st_mode), "brief must be a regular file")
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NONBLOCK", 0)
    fd = os.open(path, flags)
    try:
        info = os.fstat(fd)
        require(stat.S_ISREG(info.st_mode), "brief must be a regular file")
        require(info.st_size <= MAX_BRIEF_BYTES, "brief exceeds 1 MB")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            data = stream.read(MAX_BRIEF_BYTES + 1)
        require(len(data) <= MAX_BRIEF_BYTES, "brief exceeds 1 MB")
        return data.decode("utf-8")
    finally:
        os.close(fd)

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("validate", "compile"))
    parser.add_argument("brief", type=Path)
    args = parser.parse_args(argv)
    try:
        brief = json.loads(read_brief(args.brief), object_pairs_hook=unique_json_object)
        if args.command == "validate":
            validate(brief)
            print("Valid structural contract.")
        else:
            sys.stdout.write(compile_prompt(brief))
    except (OSError, ValueError, TypeError) as exc:
        print(f"Invalid contract: {exc}", file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
