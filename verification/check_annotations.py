#!/usr/bin/env python3
"""Check the statement records and emit the proof graph for a single TeX file.

Uses the empty formal annotations and normalized statement digest of
the manuscript annotation convention. No theorem prover is invoked.
"""

import argparse
import hashlib
import json
import re
from graphlib import TopologicalSorter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MACROS = ("coverage", "lean", "uses", "proves", "imports", "evidence")
READER = ("ReaderCites", "ReaderPlate", "ReaderFocus", "ReaderPartOf",
          "ReaderInteractive", "ReaderFormerly", "ReaderFigure")
ENV = re.compile(
    r"\\begin\{(theorem|proposition|lemma|corollary|example|remark|definition|proof)\}"
    r"(.*?)\\end\{\1\}", re.S)
FIELDS = ("objects", "hypotheses", "conclusion", "cautions", "proof_route")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def clean(text):
    return re.sub(r"(?m)(?<!\\)%.*$", "", text)


def identifiers(body, name):
    calls = re.findall(r"\\" + name + r"\{([^}]*)\}", body)
    if not calls:
        return []
    require(len(calls) == 1, f"duplicate {name}")
    ids = [key.strip() for key in calls[0].split(",")]
    require(len(set(ids)) == len(ids) and all(
        re.fullmatch(r"[A-Za-z_][A-Za-z0-9_:.'-]*", key) for key in ids),
        f"invalid identifiers in {name}")
    return ids


def digest(body):
    for macro in MACROS + READER:
        body = re.sub(r"\\" + macro + r"\{[^}]*\}", "", body)
    body = re.sub(r"\\ReaderScope\{[^}]*\}\{[^}]*\}|\\ReaderScopeEnd\b", "", body)
    return hashlib.sha256(" ".join(body.split()).encode()).hexdigest()


def read(name):
    data = json.loads((HERE / (name + ".json")).read_text())
    require(data["schema"] == f"tropical-missing-information-{name}-v1", f"{name}: unknown format")
    return data


def graph(text, rows, sources, refresh):
    nodes, proven, edges = set(), set(), set()
    require(not re.search(r"\\(?:coverage|uses|imports|proves)\{", ENV.sub("", text)),
            "annotation outside a statement or proof")
    last = None
    for match in ENV.finditer(text):
        kind, body = match.groups()
        proof = kind == "proof"
        if proof:
            require(not identifiers(body, "coverage"), "coverage belongs on the statement")
            targets = identifiers(body, "proves")
            require(len(targets) <= 1, "a proof needs one target")
            key = targets[0] if targets else last
            require(key in rows and key not in proven, f"unknown or duplicate proof of {key}")
            proven.add(key)
            last = None
        else:
            require(not identifiers(body, "proves"), "proves belongs on a proof")
            label = re.search(r"\\label\{([^}]+)\}", body)
            require(label and re.match(r"\s*\[[^\n]+\]", body), f"unnamed or unlabelled {kind}")
            last = key = label[1]
            require(key in rows and key not in nodes, f"missing record or duplicate label {key}")
            nodes.add(key)
            row = rows[key]
            require(row["coverage"] == "absent" and row["declarations"] == []
                    and row["terminal_digest"] is None and identifiers(body, "coverage") == ["absent"],
                    f"{key}: expected absent coverage")
            require(all(row.get(field, "").strip() for field in FIELDS), f"{key}: incomplete row")
            if key in refresh:
                row["statement_digest"] = digest(body)
            require(digest(body) == row.get("statement_digest"), f"{key}: statement changed")
        for dep in identifiers(body, "uses"):
            require(dep in rows and dep != key, f"{key}: invalid dependency {dep}")
            edges.add((dep, key, "solid" if proof else "dashed"))
        for dep in identifiers(body, "imports"):
            require(dep in sources, f"{key}: unknown import {dep}")
            edges.add((dep, key, "dotted"))

    require(nodes == rows.keys(), f"unmatched rows {rows.keys()-nodes}")
    require({key for key in rows if rows[key]["proof_required"]} == proven,
            f"proof mismatch {proven ^ {key for key in rows if rows[key]['proof_required']}}")
    require({dep for dep, _, kind in edges if kind == "dotted"} == sources.keys(),
            "unused imported source")
    order = TopologicalSorter()
    for dep, target, _ in edges:
        order.add(target, dep)
    order.prepare()
    lines = ["digraph manuscript {", "  rankdir=BT;", "  node [shape=box, style=filled];"]
    for key in sorted(nodes):
        lines.append(f'  "{key}" [fillcolor="#ffffff", tooltip="absent"];')
    for key in sorted(sources):
        lines.append(f'  "{key}" [shape=note, fillcolor="#eeeeee"];')
    for dep, target, style in sorted(edges):
        lines.append(f'  "{dep}" -> "{target}" [style={style}];')
    return "\n".join(lines + ["}", ""])


def check(write=False, refresh=()):
    text = clean((ROOT / "main.tex").read_text())
    definitions = clean((ROOT / "formal-annotations.tex").read_text())
    empty = re.findall(r"\\newcommand\{\\([a-z]+)\}\[1\]\{\}", definitions)
    require(sorted(empty) == sorted(MACROS), "expected six empty annotation macros")
    require(not re.search(r"\\(?:lean|evidence)\b", text), "unexpected terminal or evidence")
    require(not re.search(r"\\(?:uses|proves|imports|coverage)\b(?!\{[^{}]*\})", text),
            "malformed annotation")
    evidence = read("evidence")
    require(evidence["evidence"] == {} and evidence["note"].strip(), "check evidence status")
    sources = read("imported-sources")["sources"]
    bibliography = set(re.findall(r"\\bibitem\{([^}]+)\}", text))
    for key, source in sources.items():
        require(source["citation"] in bibliography, f"{key}: unknown bibliography key")
        require(source["pinpoint"].strip() and source["used"].strip()
                and source["conventions"], f"{key}: incomplete source")
        for match in source["conventions"]:
            require(all(match.get(field, "").strip() for field in
                        ("aspect", "requirement", "matched")), f"{key}: incomplete convention")
    data = read("claims")
    rows = {row["manuscript_label"]: row for row in data["claims"]}
    require(len(rows) == len(data["claims"]) and data["coverage_summary"] == {
        "absent": len(rows), "fragment": 0, "conditional_deduction": 0, "complete": 0},
            "duplicate claim or stale coverage count")
    require(set(refresh) <= rows.keys(), f"unknown labels {set(refresh)-rows.keys()}")
    expected = graph(text, rows, sources, refresh)
    path = HERE / "dependency-graph.dot"
    if write:
        path.write_text(expected)
    require(path.read_text() == expected, "dependency graph differs from the annotations")
    if refresh:
        (HERE / "claims.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(f"{len(rows)} statements, {len(sources)} imported sources, no formal terminals")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-graph", action="store_true")
    parser.add_argument("--refresh", metavar="LABEL", nargs="+", default=(),
                        help="update statement digests for these reviewed labels")
    args = parser.parse_args()
    check(args.write_graph, args.refresh)
