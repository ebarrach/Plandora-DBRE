"""Plandora SVN r348 | J4.1. Run from the repository root with Python 3.10+.
Read-only analysis of the reference DDL and J1 results. No MySQL connection.
The parser targets the layout of this revision, one declaration per line.
"""
import csv
import re
from pathlib import Path

SQL = Path("code/plandora/reference/r348/mysql.sql")
J1 = Path("results/step-1/foreign-keys/validation.csv")
OUT = Path("results/step-4/schema-quality/J4_1_schema_metrics.csv")
SCOPE = set("""
tool_user department area function company customer resource leader
project project_status project_history requeriment requeriment_status
requeriment_history task task_status task_history planning plan_relation
category resource_task resource_task_alloc resource_task_alloc_plann resource_capacity
""".split())
CHECKS = ("columns_exist", "arity_equal", "ordered_type_compatibility",
          "ordered_target_candidate_key")


def parse_tables(lines):
    tables = {}
    current = None
    for n, line in enumerate(lines, 1):
        s = line.strip().lower().rstrip(",").strip()
        match = re.fullmatch(r"create table (\w+)\s*\(", s)
        if match and match[1] in SCOPE:
            current = match[1]
            tables[current] = {"start": n, "cols": {}, "pk": []}
        elif current:
            t = tables[current]
            if re.fullmatch(r"\)\s*;", s):
                t["end"] = n
                current = None
            elif pk := re.fullmatch(r"primary key\s+\w+\s*\((.+)\)", s):
                t["pk"] = [c.strip() for c in pk[1].split(",")]
            elif s:
                col = re.fullmatch(r"(\w+)\s+([a-z]+(?:\s*\([\d, ]+\))?)(?:\s+(not null|null))?", s)
                if not col or col[1] in t["cols"]:
                    raise ValueError(f"Unexpected declaration at mysql.sql:{n}: {s}")
                t["cols"][col[1]] = (col[2].replace(" ", ""), col[3], n)
    if current or SCOPE != tables.keys():
        raise ValueError(f"Check table boundaries and scope: {SCOPE - tables.keys()}")
    return tables


def read_keys(lines):
    with J1.open(encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["scope"] == "internal"]
    validated = {r["constraint"].lower(): r for r in rows}
    keys = {name: [] for name in SCOPE}
    seen = set()
    for n, line in enumerate(lines, 1):
        s = " ".join(line.lower().split())
        if not s.startswith("alter table ") or "foreign key" not in s:
            continue
        m = re.match(r"alter table (\w+) add constraint (\w+) foreign key\s*\(([^)]+)\) references (\w+)", s)
        if not m:
            raise ValueError(f"Unexpected FK at mysql.sql:{n}")
        src, name, cols, dst = m.groups()
        if src in SCOPE:
            internal = dst in SCOPE
            passed = False
            if internal:
                if name in seen or name not in validated or int(validated[name]["start_line"]) != n:
                    raise ValueError(f"J1 and DDL disagree: {name}, line {n}")
                seen.add(name)
                passed = all(validated[name][k].lower() == "true" for k in CHECKS)
            keys[src].append((name, n, cols.replace(" ", "").split(","), internal, passed))
    if seen != validated.keys() or len(seen) != len(rows):
        raise ValueError("Check internal FK coverage in J1 and mysql.sql")
    return keys


def main():
    lines = SQL.read_text(encoding="utf-8-sig").splitlines()
    tables = parse_tables(lines)
    keys = read_keys(lines)
    rows = []
    for name, t in tables.items():
        cols, pk = t["cols"], t["pk"]
        internal = [k for k in keys[name] if k[3]]
        covered = {c for k in keys[name] for c in k[2]}
        # Review candidates only. A name or SQL type does not establish a business rule.
        candidates = [f"{c} (L{n})" for c, (_, _, n) in cols.items()
                      if (c.endswith("_id") or c == "created_by") and c not in covered]
        flags = [f"{c} {typ} (L{n})" for c, (typ, _, n) in cols.items()
                 if typ in ("varchar(1)", "int(1)")]
        rows.append(dict(
            table=name, ddl_lines=f"{t['start']}-{t['end']}", columns=len(cols),
            explicit_not_null=sum(v[1] == "not null" for v in cols.values()),
            explicit_null=sum(v[1] == "null" for v in cols.values()),
            nullability_unspecified=sum(v[1] is None for v in cols.values()),
            primary_key=", ".join(pk), pk_width=len(pk),
            internal_fk=len(internal), j1_passed=sum(k[4] for k in internal),
            internal_fk_evidence=" | ".join(f"{k[0]} (L{k[1]})" for k in internal),
            review_possible_references=" | ".join(candidates),
            review_small_domains=" | ".join(flags),
            split_date={"cap_year", "cap_month", "cap_day"} <= cols.keys()))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print("Plandora r348 | J4.1")
    print("Tables:", len(rows), "| Columns:", sum(r["columns"] for r in rows))
    print("Tables with PK:", sum(r["pk_width"] > 0 for r in rows),
          "| Composite PK:", sum(r["pk_width"] > 1 for r in rows))
    print("Internal FK:", sum(r["internal_fk"] for r in rows),
          "| Passed all four J1 checks:", sum(r["j1_passed"] for r in rows))
    for r in rows:
        if r["review_possible_references"]:
            print("Review:", r["table"], r["review_possible_references"])
    print("CSV:", OUT)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        raise SystemExit(f"Check repository root and r348 inputs: {error}") from error
