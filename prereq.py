"""Standards, their prerequisites and their components, read from cache/.

Prerequisites come from the SAP Coherence Map, which is standard-level (not
learning-component-level), so they are keyed by CCSS statement code. The files are
written by sync_learning_commons.py and cover every level, so nothing is fetched here.

Licence CC BY 4.0: show the attribution wherever this data is displayed.
"""
import json
from pathlib import Path

CACHE = Path(__file__).parent / "cache" / "prereqs.json"
_read = {}


def _json(path):
    """The file's contents, parsed once and kept until the file changes. Every
    template registering itself used to parse components.json again: 1,392 times,
    most of the time it takes to make a sheet (9 seconds on an older phone). Callers
    only read what comes back; it is shared, so do not change it."""
    stamp = path.stat().st_mtime_ns
    if _read.get(path, (None,))[0] != stamp:
        _read[path] = (stamp, json.loads(path.read_text()))
    return _read[path][1]


def load_cache():
    return _json(CACHE)


def describe(code, cache=None):
    """Human-readable text for a standard code, or None."""
    cache = cache if cache is not None else load_cache()
    if code in cache["standards"]:
        return cache["standards"][code].get("description")
    return cache["descriptions"].get(code)


def prerequisites(code, cache=None):
    """Standards the Coherence Map places before `code`.

    Returns (codes, source), source saying whether they came from its parts. Raises if
    the code is unknown - a guessed progression would send the next test after the
    wrong skill, which is worse than stopping.
    """
    cache = cache if cache is not None else load_cache()
    entry = cache["standards"].get(code)
    if entry is not None:
        subs = entry.get("substandards") or []
        if not entry["prereqs"] and subs:
            # The map hangs the progression off the sub-standards; union them.
            out = []
            for s in subs:
                if s in cache["standards"]:
                    out += cache["standards"][s]["prereqs"]
            return sorted(set(out)), "cache(substandards)"
        return list(entry["prereqs"]), "cache"

    raise RuntimeError(f"{code} is not in cache/prereqs.json. Check the code, or run "
                       "sync_learning_commons.py; do not guess a progression.")


COMPONENT_CACHE = Path(__file__).parent / "cache" / "components.json"


def load_components():
    if COMPONENT_CACHE.exists():
        return _json(COMPONENT_CACHE)
    return {"by_standard": {}}


def components_of(code):
    """{component_id: description} for a standard.

    The Coherence Map relates standards, not components, so these carry no
    prerequisite edges. They answer a different question: which *part* of a
    standard is weak - subtraction rather than division inside 6.NS.B.3.
    """
    return load_components()["by_standard"].get(code, {})


def sheet_components(code):
    """The components of `code` a written answer can show, {id: description}.
    Those needing a drawing or a free explanation are listed in `not_on_sheet`."""
    cache = load_components()
    skip = cache.get("not_on_sheet", {})
    return {c: d for c, d in (cache["by_standard"].get(code) or {}).items() if c not in skip}


def component_name(cid):
    for comps in load_components()["by_standard"].values():
        if cid in comps:
            return comps[cid]
    return None


def grade_of(code):
    """Leading grade number of a CCSS code; None for K and high school."""
    head = code.split(".")[0]
    return int(head) if head.isdigit() else None


if __name__ == "__main__":
    import sys
    cache = load_cache()
    for code in (sys.argv[1:] or ["6.NS.B.3", "7.RP.A.3", "7.EE.B.4"]):
        try:
            codes, src = prerequisites(code, cache)
        except RuntimeError as e:
            print(f"{code}: {e}")
            continue
        print(f"{code} ({describe(code, cache)})\n  via {src}")
        for c in codes:
            print(f"   <- {c}  grade {grade_of(c)}  {describe(c, cache)}")
