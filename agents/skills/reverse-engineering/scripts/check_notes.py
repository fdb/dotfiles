#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.11"
# ///
"""Check the notes of a reverse-engineering workspace.

    uv run check_notes.py <workspace-folder>

Checks hypotheses.csv (columns, ids, statuses, evidence), that FINDINGS.md and DIARY.md exist and have
the closing sections, that findings mark their level of evidence, and that no long secret-like value
sits in the notes. Exits 1 when a check fails. Warnings do not fail the run.
"""
import csv
import re
import sys
from pathlib import Path

COLUMNS = ["id", "date", "hypothesis", "prediction", "experiment", "result", "status", "evidence"]
STATUSES = {"open", "confirmed", "refuted"}
LEVELS = re.compile(r"\b(read|reproduced|observed|assumed|inferred|disassembled|not tested)\b", re.I)
SECRET = re.compile(r"(?<![A-Za-z0-9+/_-])(?=[A-Za-z0-9+/_-]*\d)(?=[A-Za-z0-9+/_-]*[A-Za-z])[A-Za-z0-9+/_-]{32,}={0,2}")
HEX_DIGEST = re.compile(r"^[0-9a-f]{40}$|^[0-9a-f]{64}$")

errors: list[str] = []
warnings: list[str] = []


def check_hypotheses(path: Path) -> None:
    with path.open(newline="") as f:
        rows = list(csv.reader(f))
    if not rows or [c.strip() for c in rows[0]] != COLUMNS:
        errors.append(f"{path.name}: header must be {','.join(COLUMNS)}")
        return
    seen = set()
    for n, row in enumerate(rows[1:], start=2):
        if len(row) != len(COLUMNS):
            errors.append(f"{path.name}:{n}: {len(row)} columns, expected {len(COLUMNS)}")
            continue
        r = dict(zip(COLUMNS, (c.strip() for c in row)))
        where = f"{path.name}:{n} ({r['id'] or '?'})"
        if not r["id"] or r["id"] in seen:
            errors.append(f"{where}: id missing or repeated")
        seen.add(r["id"])
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["date"]):
            errors.append(f"{where}: date must be YYYY-MM-DD")
        if r["status"] not in STATUSES:
            errors.append(f"{where}: status must be one of {sorted(STATUSES)}")
        for col in ("hypothesis", "prediction", "experiment"):
            if not r[col]:
                errors.append(f"{where}: {col} is empty; a hypothesis needs a prediction and an experiment that could fail")
        if r["status"] in ("confirmed", "refuted"):
            if not r["result"]:
                errors.append(f"{where}: {r['status']} without a result")
            if not r["evidence"]:
                errors.append(f"{where}: {r['status']} without evidence (a file and place, or a script)")
        if r["status"] == "open" and not r["result"] and "not run" not in r["experiment"].lower():
            warnings.append(f"{where}: open with no result; say in the experiment column why it was not run, if it was not")


def check_markdown(path: Path, need_closing: bool) -> None:
    text = path.read_text(errors="replace")
    if need_closing:
        if not re.search(r"^#+ .*not (looked at|examined|known)", text, re.I | re.M):
            errors.append(f"{path.name}: no closing section on what was not looked at or is not known")
        if not LEVELS.search(text):
            errors.append(f"{path.name}: no level of evidence anywhere (read, reproduced, observed, assumed)")
    for n, line in enumerate(text.split("\n"), start=1):
        for m in SECRET.finditer(line):
            value = m.group(0)
            if HEX_DIGEST.match(value) or value.count("/") > 2 or value.count("-") >= 4:
                continue  # a file hash, a path, or an identifier in hyphenated groups
            warnings.append(f"{path.name}:{n}: a {len(value)}-character value ({value[:6]}…); cite secrets by place and a short prefix")


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    root = Path(sys.argv[1])
    hyp, findings, diary = root / "hypotheses.csv", root / "FINDINGS.md", root / "DIARY.md"
    for required in (hyp, findings, diary):
        if not required.exists():
            errors.append(f"{required.name}: missing")
    if hyp.exists():
        check_hypotheses(hyp)
    if findings.exists():
        check_markdown(findings, need_closing=True)
    if diary.exists():
        check_markdown(diary, need_closing=False)
        if not re.search(r"^#+ .*\d{1,2}:\d{2}|^#+ .*\d{4}-\d{2}-\d{2}", diary.read_text(errors="replace"), re.M):
            errors.append("DIARY.md: entries need a time or date in their heading")
    for w in warnings:
        print("warning:", w)
    for e in errors:
        print("error:  ", e)
    print(f"{len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
