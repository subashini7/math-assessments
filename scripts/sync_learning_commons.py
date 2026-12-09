"""Rebuild the K-12 curriculum cache from the Learning Commons bulk export.

    python3 scripts/sync_learning_commons.py --data DIR     # DIR holds nodes.jsonl, relationships.jsonl
    python3 scripts/sync_learning_commons.py --download DIR # fetch the export into DIR first
    ... --version v1.18.0                           # a newer export than the last one used

The export is public and needs no API key:
https://docs.learningcommons.org/knowledge-graph/using-knowledge-graph/local-files

Writes into cache/:
  syllabus.json    every grade's roster, K-8 plus HS, at one level of detail
  components.json  learning components for every roster standard (added, never replaced)
  prereqs.json     Coherence Map prerequisites for every roster standard, brought up to date

One level of detail for every grade: the leaf standard. A standard whose parts
are lettered (5.NF.B.5 -> 5.NF.B.5.a, 5.NF.B.5.b; type "Component" in the source)
is listed as its parts, because the Coherence Map hangs its prerequisites off
the parts. California's own additions (5.OA.A.2.1) are separate standards and
are listed alongside, not instead. `parts` records parent -> parts so a parent
already tested still counts for its parts.

High school has no grade levels; California groups it into courses. The roster
key "HS" holds each HS-coded standard once, and `hs_courses` says which courses
teach it; advanced standards that California puts in no course are in "HS" only.

Calculus and AP Probability & Statistics are rosters of their own. California
numbers both 1.0, 2.0 ..., so their codes get a prefix here that is ours, not the
source's: CALC-1.0, APSTAT-1.0. They sit outside CCSS, and the export has no
learning components or prerequisites for them.

Entries already in components.json are kept as they are: the recorded papers were
marked against them, and adding never-asked parts to a standard already worked on
would change what the planner picks. Prerequisites are not tied to papers, so a
changed one replaces the old, and every change is printed.

A standard new to the cache has not been checked for parts a written answer cannot
show. The run lists them; add those parts to `not_on_sheet` in components.json.

Learning Commons data is CC BY 4.0.
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent.parent))   # the library is in the repository root
import argparse, collections, datetime, json, re, subprocess
from pathlib import Path

VERSION = "v1.17.0"
EXPORT = "https://cdn.learningcommons.org/knowledge-graph/{}/exports"
CA_FRAMEWORK = "California Common Core State Standards - Mathematics"
CACHE = Path(__file__).resolve().parent.parent / "cache"
GRADES = ["K", "1", "2", "3", "4", "5", "6", "7", "8"]
HS_COURSES = ["Algebra I", "Geometry", "Algebra II",
              "Mathematics I", "Mathematics II", "Mathematics III"]
# course name in the export -> (roster key, code prefix)
OWN_NUMBERING = {"Calculus Standards": ("Calculus", "CALC-"),
                 "Advanced Placement Probability and Statistics Standards": ("AP Statistics", "APSTAT-")}
ATTRIBUTION = "Knowledge Graph is provided by Learning Commons under the CC BY-4.0 license."


def download(dest, version):
    dest.mkdir(parents=True, exist_ok=True)
    for f in ("nodes.jsonl", "relationships.jsonl"):
        subprocess.run(["curl", "-sSfL", f"{EXPORT.format(version)}/{f}", "-o", str(dest / f)], check=True)


def load(data):
    items, lcs, frameworks = {}, {}, {}
    with open(data / "nodes.jsonl", encoding="utf-8") as fh:
        for line in fh:
            if '"Mathematics"' not in line:
                continue
            n = json.loads(line)
            p, labels = n["properties"], n["labels"]
            if "StandardsFrameworkItem" in labels:
                items[n["identifier"]] = p
            elif "LearningComponent" in labels:
                lcs[n["identifier"]] = p.get("description")
            elif "StandardsFramework" in labels:
                frameworks[n["identifier"]] = p
    children = collections.defaultdict(list)
    supports = collections.defaultdict(list)
    builds = []
    with open(data / "relationships.jsonl", encoding="utf-8") as fh:
        for line in fh:
            if '"hasChild"' not in line and '"supports"' not in line and '"buildsTowards"' not in line:
                continue
            r = json.loads(line)
            s, t = r["source_identifier"], r["target_identifier"]
            if r["label"] == "hasChild":
                children[s].append(t)
            elif r["label"] == "supports" and s in lcs:
                supports[t].append(s)
            elif r["label"] == "buildsTowards":
                builds.append((s, t))
    return items, lcs, frameworks, children, supports, builds


def is_standard(p):
    return p.get("normalizedStatementType") == "Standard"


def code_of(p):
    """The statement code. California's own high school additions come with a dot
    where every other code has a hyphen (HSF.LE.B.6); write them all one way."""
    code = p.get("statementCode")
    return re.sub(r"^(HS[A-Z])\.", r"\1-", code) if code else code


def walk(root, items, children):
    """Every item under `root`, with the chain of grouping names above it."""
    out, stack = {}, [(root, ())]
    while stack:
        u, path = stack.pop()
        for c in children.get(u, []):
            if c in items and c not in out:
                p = items[c]
                name = p.get("description") if not is_standard(p) else None
                out[c] = path
                stack.append((c, path + ((p.get("statementType"), name),)))
    return out


def grades_of(p):
    g = p.get("gradeLevel") or "[]"
    return json.loads(g) if isinstance(g, str) else g


def build(items, lcs, frameworks, children, supports, builds):
    root = next(u for u, p in frameworks.items()
                if p.get("name") == CA_FRAMEWORK and str(p.get("isCurrent")).lower() == "true")
    tree = walk(root, items, children)

    def parts_of(u):
        return [c for c in children.get(u, [])
                if c in items and is_standard(items[c]) and items[c].get("statementType") == "Component"]

    rosters = {g: {} for g in GRADES + ["HS"] + [k for k, _ in OWN_NUMBERING.values()]}
    parts, courses = {}, {c: [] for c in HS_COURSES}
    leaf_uuid, parent_desc = {}, {}
    for u, path in tree.items():
        p = items[u]
        code = code_of(p)
        if not is_standard(p) or not code or code.startswith("MP"):
            continue
        course = next((n for t, n in path if t == "Course"), None)
        if course in OWN_NUMBERING:
            key, prefix = OWN_NUMBERING[course]
            rosters[key][prefix + code] = p.get("description")
            continue
        kids = parts_of(u)
        if kids:
            parts[code] = sorted(items[k]["statementCode"] for k in kids)
            parent_desc[code] = p.get("description")
            continue
        if code.startswith("HS"):
            # Most are listed under a course; the advanced ones (vectors, matrices,
            # expected value ...) only under their conceptual category.
            rosters["HS"].setdefault(code, p.get("description"))
            if course in courses and code not in courses[course]:
                courses[course].append(code)
        else:
            g = grades_of(p)
            if len(g) != 1 or g[0] not in rosters:
                continue
            rosters[g[0]][code] = p.get("description")
        leaf_uuid.setdefault(code, []).append(u)
    # the parents are tested under their own codes too; their components are needed
    for u in tree:
        code = items[u].get("statementCode")
        if code in parts:
            leaf_uuid.setdefault(code, []).append(u)

    def order(kv):                      # CALC-2.0 before CALC-10.0; the rest as text
        own = re.fullmatch(r"[A-Z]+-(\d+)\.(\d+)", kv[0])
        return (int(own[1]), int(own[2]), "") if own else (0, 0, kv[0])
    rosters = {g: dict(sorted(r.items(), key=order)) for g, r in rosters.items()}
    courses = {c: sorted(v) for c, v in courses.items()}

    components = {}
    for code, us in leaf_uuid.items():
        comp = {}
        for u in us:
            for lc in supports.get(u, []):
                comp[lc] = lcs[lc]
        if comp:
            components[code] = dict(sorted(comp.items(), key=lambda kv: kv[1] or ""))

    # Coherence Map edges sit on the Multi-State CCSS items; join by code.
    pre = collections.defaultdict(set)
    desc = {}
    for s, t in builds:
        if s in items and t in items:
            pre[items[t]["statementCode"]].add(items[s]["statementCode"])
            desc[items[s]["statementCode"]] = items[s].get("description")
    desc.update({c: d for c, d in parent_desc.items() if d})   # California's wording wins
    return rosters, parts, courses, components, pre, desc


def write(rosters, parts, courses, components, pre, desc, version):
    today = datetime.date.today().isoformat()
    syl_path = CACHE / "syllabus.json"
    syl = json.loads(syl_path.read_text())
    old = {g: set(r) for g, r in syl["grades"].items()}
    syl["source"] = f"California Common Core State Standards - Mathematics, Learning Commons knowledge graph export {version}, rebuilt {today}"
    syl["grades"] = rosters
    syl["grades_note"] = (
        "Every grade K-8 and HS is the complete California roster at one level of detail: "
        "the leaf standard. A standard with lettered parts is listed as its parts (see `parts`); "
        "California additions such as 5.OA.A.2.1 are listed alongside. HS holds each HS-coded "
        "standard once; `hs_courses` maps the six CCSS courses to their standards, and advanced "
        "standards that belong to no course are in HS only. Calculus and AP "
        "Statistics are separate rosters; the CALC- and APSTAT- prefixes are ours, because California "
        "numbers both 1.0, 2.0 ..., and they have no components or prerequisites in the export. "
        "Mathematical Practices (MP1-MP8) are not content standards and are not included. "
        "Descriptions are verbatim from Learning Commons. Rebuilt by sync_learning_commons.py.")
    syl["parts"] = dict(sorted(parts.items()))
    syl["parts_note"] = ("Parent standard -> its lettered parts. A parent tested under its own code "
                         "(older sheets) counts as asked for each of its parts.")
    syl["hs_courses"] = courses
    syl["attribution"] = ATTRIBUTION
    syl_path.write_text(json.dumps(syl, indent=1, ensure_ascii=False) + "\n")

    comp_path = CACHE / "components.json"
    comp = json.loads(comp_path.read_text())
    added_c = [c for c in components if c not in comp["by_standard"]]
    for c in added_c:
        comp["by_standard"][c] = components[c]
    if added_c:
        comp["source"] += f"; {len(added_c)} standards added {today} from the Learning Commons export {version}"
    comp_path.write_text(json.dumps(comp, indent=2, ensure_ascii=False))

    pre_path = CACHE / "prereqs.json"
    pc = json.loads(pre_path.read_text())
    every = {c for r in rosters.values() for c in r}
    added_p, changed = [], []
    for code in sorted(every | set(parts)):
        # A parent's prerequisites are those of its parts, so it has none of its own.
        now = [] if code in parts else sorted(pre.get(code, []))
        if code in pc["standards"]:
            entry = pc["standards"][code]
            if sorted(entry["prereqs"]) != now:
                changed.append((code, set(entry["prereqs"]), set(now)))
                entry["prereqs"] = now
            if code in parts:
                entry["substandards"] = parts[code]
            continue
        g = next((g for g, r in rosters.items() if code in r),
                 "HS" if code.startswith("HS") else code.split(".")[0])
        d = next((r[code] for r in rosters.values() if code in r), None) or desc.get(code)
        entry = {"description": d, "grade": g, "prereqs": now}
        if code in parts:
            entry["substandards"] = parts[code]
        pc["standards"][code] = entry
        added_p.append(code)
    for code, d in desc.items():
        if d and code not in pc["descriptions"] and code not in pc["standards"]:
            pc["descriptions"][code] = d
    if added_p or changed:
        pc["source"] += f"; {len(added_p)} standards added, {len(changed)} changed {today} from the Learning Commons export {version}"
    pre_path.write_text(json.dumps(pc, indent=2, ensure_ascii=False))

    print(f"{'grade':<14}{'before':>7}{'after':>7}")
    for g, r in rosters.items():
        print(f"{g:<14}{len(old.get(g, ())):>7}{len(r):>7}")
    for g in old:
        gone = sorted(old[g] - set(rosters.get(g, {})))
        if gone:
            print(f"  grade {g} no longer listed (now listed as parts): {', '.join(gone)}")
    print(f"HS courses: " + ", ".join(f"{c} {len(v)}" for c, v in courses.items()))
    print(f"components: added {len(added_c)} standards, kept {len(comp['by_standard']) - len(added_c)}")
    print(f"prereqs: added {len(added_p)} standards, "
          f"{sum(1 for c in added_p if pc['standards'][c]['prereqs'])} with Coherence Map edges")
    print(f"prereqs: changed {len(changed)}")
    for code, was, now in changed:
        print(f"  {code}: " + ", ".join([f"+{c}" for c in sorted(now - was)] + [f"-{c}" for c in sorted(was - now)]))
    if added_c:
        print("check these for parts a written answer cannot show: " + ", ".join(sorted(added_c)))
    missing = sorted(c for c in every if c not in comp["by_standard"])
    if missing:
        print(f"no learning components in the export for {len(missing)}: {', '.join(missing[:12])}"
              + (" ..." if len(missing) > 12 else ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--data", type=Path, help="directory holding nodes.jsonl and relationships.jsonl")
    g.add_argument("--download", type=Path, help="download the export into this directory first")
    ap.add_argument("--version", default=VERSION, help=f"which export, such as {VERSION} (the default)")
    a = ap.parse_args()
    data = a.data or a.download
    if a.download:
        download(data, a.version)
    write(*build(*load(data)), a.version)


if __name__ == "__main__":
    main()
