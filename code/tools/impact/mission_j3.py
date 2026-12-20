"""Canonical J3 coverage and source-backed impacts, without replacing historical files."""
import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"extraction"))
from mission import BASE, csv_out, read_csv
from mission_sql import method_spans

SCENARIOS = {
    "S1": ("task.created_by", "Rename to creator_user_id", "retained", "",
           "Retain parameter 8 and legacy projection alias during coordinated cutover.",
           "Compare all (id, creator) values including NULL. Restore prior name and consumers under write freeze."),
    "S2": ("task.is_unpredictable", "Enforce 0/1 and NOT NULL DEFAULT 0", "retained", "",
           "Review explicit NULL binds and preserve 0/1 numeric result.",
           "Confirm NULL meaning and CHECK enforcement. Archive original values and reconcile intervening writes on rollback."),
    "S3": ("plan_relation.plan_related_id", "Add destination FK to planning.id", "retained", "",
           "Keep composite PK. Validate type and orphan handling. Delete both roles before parent under transaction.",
           "Inventory orphans and index. Test RESTRICT and delete paths. Undo FK and separately restore any quarantined rows."),
    "S4": ("planning.description", "Rename to details", "retained", "",
           "Update projection, INSERT and UPDATE columns, retain old ResultSet label temporarily.",
           "Compare escaped text, NULL and large values. Coordinate all subtype readers and rename back during rollback."),
    "S5": ("project.name", "Rename to title", "retained", "",
           "Replace physical name in selects, filters, order and writes. Preserve PROJECT_NAME/PARENT_PROJECT_NAME aliases.",
           "Compare retained values and ordering. Audit configured reports before cutover. Roll back schema and clients together."),
    "S6": ("requeriment.is_acceptance", "Drop obsolete column", "reserve", "",
           "Archive all values by id. Bound static absence and scan runtime SQL before authorizing removal.",
           "Recover exact definition and values from backup if removal is approved. A missing column cannot preserve writes."),
    "S7": ("resource.cost_per_hour", "Drop legacy rate column", "reserve", "",
           "Migrate or adapt installer conversion and review EVA template. Preserve resource_capacity.cost_per_hour.",
           "Snapshot rate and PK, check cents conversion. Defer removal until install/upgrade and report dependencies are settled."),
    "S8": ("requeriment", "Rename table to requirement", "retained", "",
           "Rename SQL identifiers and verify FK catalog and report SQL. Preserve column names and Java identities.",
           "Validate DDL boundary and stored SQL. Test create/read/update/delete and reverse rename on clone."),
    "S9": ("resource_task.estimated_time", "Use an exact decimal duration", "retained", "",
           "Use BigDecimal throughout reads, writes and arithmetic. Evaluate history storage and chart units.",
           "Approve scale, unit and rounding. Preserve integer values and block inverse conversion if any fraction cannot be represented."),
    "S10": ("tool_user.name;tool_user.email;tool_user.phone", "Split profile into user_profile", "retained", "",
            "Use PK=FK profile id and explicit projections. Bind moved fields separately in the same transaction.",
            "Define profile optionality, preserve NULL distinctions, verify one-to-one counts and reconcile both tables before reversal."),
    "S11": ("resource_task_alloc;resource_task_alloc_plann", "Unify actual and planned allocations", "retained", "",
            "Add allocation_type to PK and every operation filter. Keep resource_task tuple FK intact.",
            "Compare sums and rows per discriminator. Split data back using type and restore each original PK before rollback."),
    "S12": ("task.priority", "Add task priority", "retained", "",
            "Add after agreeing values and NULL/default semantics. Extend TaskTO, DAO and explicitly selected UI bindings.",
            "Test old named INSERTs and new reads. Preserve newly collected priorities before any removal on rollback."),
    "S13": ("plan_relation.plan_related_id", "Add destination FK to planning.id", "duplicate", "S3",
            "Retain polymorphism check as an explicit precondition of S3.",
            "See S3. Check all discriminator values on clone before enforcing.")
}
DAO="java/com/pandora/dao/"
DDL="mysql.sql"
# Short, independently reviewable anchors, especially JDBC binds and ResultSet consumers.
ANCHORS = {
    "S1": [(DAO+"TaskDAO.java",619,638,"INSERT/JDBC parameters"),(DAO+"TaskDAO.java",1000,1011,"ResultSet mapping"),
           (DAO+"ResourceTaskDAO.java",552,553,"ResultSet mapping"),("java/com/pandora/bus/TaskBUS.java",78,80,"Indirect creator authorization")],
    "S2": [(DAO+"TaskDAO.java",619,638,"INSERT/JDBC parameters"),(DAO+"TaskDAO.java",695,712,"UPDATE/JDBC parameters"),
           (DAO+"TaskDAO.java",1026,1030,"ResultSet Boolean mapping"),("java/com/pandora/bus/gadget/PredictableTaskHighchartGadget.java",127,161,"SELECT and chart mapping")],
    "S3": [(DAO+"PlanningRelationDAO.java",41,46,"SELECT/ResultSet site"),(DAO+"PlanningRelationDAO.java",164,169,"INSERT/JDBC parameters"),
           (DAO+"PlanningRelationDAO.java",188,191,"DELETE/JDBC parameters"),(DAO+"TaskDAO.java",825,846,"Indirect delete ordering"),
           (DAO+"CostDAO.java",530,566,"Indirect out-of-scope delete ordering")],
    "S4": [(DAO+"PlanningDAO.java",61,76,"INSERT/JDBC parameters"),(DAO+"PlanningDAO.java",103,116,"UPDATE/JDBC parameters"),
           (DAO+"PlanningDAO.java",389,395,"ResultSet mapping"),(DAO+"TaskDAO.java",1000,1009,"Indirect subtype mapping")],
    "S5": [(DAO+"ProjectDAO.java",523,533,"INSERT/JDBC parameters"),(DAO+"ProjectDAO.java",601,611,"UPDATE/JDBC parameters"),
           (DAO+"ProjectDAO.java",447,450,"ResultSet mapping"),(DAO+"ProjectDAO.java",169,190,"SELECT parent alias")],
    "S6": [(DDL,260,260,"DDL only in audited text")],
    "S7": [(DDL,1354,1362,"Installation conversion"),("EVA.jrxml",1,95,"Report template candidate")],
    "S8": [(DAO+"RequirementDAO.java",805,817,"INSERT/JDBC parameters"),(DAO+"RequirementDAO.java",885,900,"UPDATE/JDBC parameters"),
           (DAO+"RequirementDAO.java",992,998,"DELETE/JDBC parameters"),(DAO+"RequirementDAO.java",1138,1169,"ResultSet contract")],
    "S9": [(DAO+"ResourceTaskDAO.java",876,900,"INSERT/JDBC parameters"),(DAO+"ResourceTaskDAO.java",1038,1072,"UPDATE/JDBC parameters"),
           (DAO+"ResourceTaskDAO.java",1574,1582,"ResultSet integer conversion"),(DAO+"RequirementDAO.java",215,223,"ResultSet integer conversion"),
           (DAO+"TaskHistoryDAO.java",446,452,"Indirect history integer conversion")],
    "S10": [(DAO+"UserDAO.java",126,141,"INSERT/JDBC parameters"),(DAO+"UserDAO.java",199,218,"UPDATE/JDBC parameters"),
            (DAO+"UserDAO.java",559,566,"ResultSet profile mapping"),(DAO+"CustomerDAO.java",111,118,"Indirect participation profile read")],
    "S11": [(DAO+"ResourceTaskAllocDAO.java",55,64,"SELECT/JDBC tuple"),(DAO+"ResourceTaskAllocDAO.java",248,261,"ResultSet tuple"),
            (DAO+"ResourceTaskAllocPlannedDAO.java",27,35,"INSERT/JDBC tuple"),(DAO+"TaskDAO.java",815,824,"Indirect task allocation cleanup")],
    "S12": [(DAO+"TaskDAO.java",619,638,"Proposed INSERT/JDBC parameters"),(DAO+"TaskDAO.java",695,715,"Proposed UPDATE/JDBC parameters"),
            (DAO+"TaskDAO.java",1000,1032,"Proposed ResultSet mapping"),("java/com/pandora/gui/struts/action/TaskAction.java",709,719,"Proposed UI mapping")],
}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path.cwd())
    parser.add_argument("--results",type=Path,default=Path("results"))
    args=parser.parse_args()
    root=args.root.resolve()
    results=(root/args.results).resolve()
    out=results/"step-3/completion"
    revision=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip()
    catalog=json.loads((results/"bonus-b/schema-33.json").read_text(encoding="utf-8"))
    table_map={t["name"]:t for t in catalog["tables"]}
    historical={re.match(r'S\d+',p.name)[0]:p.relative_to(root).as_posix()
        for p in (root/"results/step-3/scenarios").glob("S*.md")}
    assert set(SCENARIOS)==set(historical)
    access=[]
    for path in ["sqlinspect-observations.csv","complementary-java.csv","report-sql.csv"]:
        access.extend(read_csv(results/"bonus-b"/path))
    cache={}
    matrix=[]
    registry=[]

    def anchor(sid,path,start,end,kind,role,certainty,provenance,statement=""):
        if path not in cache:
            src=(root/path).read_text(encoding="latin1")
            cache[path]=(src.splitlines(),[(src.count("\n",0,a)+1,src.count("\n",0,b)+1,n) for a,b,n in method_spans(src)])
        lines,methods=cache[path]
        assert 1<=start<=end<=len(lines),(path,start,end)
        obj,_,_,_,adapt,validate=SCENARIOS[sid]
        method=next((m for a,b,m in reversed(methods) if a<=start<=b),"") if path.endswith(".java") else ""
        matrix.append(dict(scenario_id=sid,objet_modifié=obj,composant_impacté=Path(path).stem,méthode=method,
            chemin_source=path,lignes_source=f"{start}-{end}",type_impact=kind,direct_ou_indirect=role,
            provenance=provenance,preuve="\n".join(lines[start-1:end]),requête_ou_fragment=statement,
            degré_certitude=certainty,adaptation_proposée=adapt,validation_et_retour=validate,
            source_revision="SVN r348",commit=revision))

    for sid,(obj,change,status,duplicate,adapt,validate) in SCENARIOS.items():
        objects=obj.split(";")
        for item in objects:
            table,_,column=item.partition(".")
            t=table_map[table]
            line=next((c["line"] for c in t["columns"] if c["name"]==column), t["start_line"])
            assert column=="" or sid=="S12" or any(c["name"]==column for c in t["columns"])
            anchor(sid,(BASE/DDL).as_posix(),line,line,"DDL anchor","direct",
                   "Source table; proposed column absent" if sid=="S12" else "DDL observed","J1 + source")
            if sid in {"S3","S8","S10","S11","S13"}:
                for f in catalog["foreign_keys"]:
                    if table in {f["table"],f["target"]}:
                        anchor(sid,(BASE/DDL).as_posix(),f["start_line"],f["end_line"],
                               "Constraint context","indirect","Declared FK context; impact depends on operation","J1 + source")
        for file,start,end,kind in ANCHORS.get(sid,[]):
            anchor(sid,(BASE/file).as_posix(),start,end,kind,
                   "hypothetical" if kind.startswith(("Proposed","Report")) else "indirect" if kind.startswith("Indirect") else "direct",
                   "Reviewed source; proposal unexecuted","Source review")
        if status=="duplicate":
            selected=[]
        else:
            selected=[q for q in access if set(objects)&(set(json.loads(q["tables"]))|set(json.loads(q["columns"])))]
        for q in selected:
            origin=q["provenance"]
            template=origin in {"Seed report SQL","JRXML query"}
            anchor(sid,q["path"],int(q["start_line"]),int(q["end_line"]),q["operation"],
                   "hypothetical" if template else "direct","Template/seed presence; deployment uncertain" if template else
                   "Lexical SQL attribution; check branch and runtime",origin+" "+q["id"],q["query"])
        registry.append(dict(id=sid,change=change,scope="Historical 24; boundary reviewed separately",object=obj,
            canonical_status=status,duplicate_of=duplicate,historical_sheet=historical[sid],adaptation=adapt,
            migration_validation_rollback=validate,matrix_rows=sum(r["scenario_id"]==sid for r in matrix),
            verification="Source and export anchors checked; migration proposed only"))
    retain={r["id"] for r in registry if r["canonical_status"]=="retained"}
    assert len(retain)>=10 and len({SCENARIOS[s][1] for s in retain})==len(retain)
    assert all(any(r["scenario_id"]==s and r["chemin_source"].endswith(".java") and r["méthode"] for r in matrix) for s in retain)
    csv_out(out/"canonical-scenarios.csv",registry)
    csv_out(out/"impact-matrix.csv",matrix)
    print(f"{len(retain)} retained distinct, {len(registry)} historical IDs, {len(matrix)} sourced impact rows")


if __name__=="__main__":
    main()
