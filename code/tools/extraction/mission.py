"""Reproduce the evidence supplement without replacing the J1–J4 exports.

Run from the repository root with Python 3.12. Inputs and outputs are local.
"""
import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

from mission_sql import START, java_queries, method_spans, report_queries, sql_evidence

ADDED = ("cost", "cost_status", "cost_installment", "cost_history", "expense",
         "invoice", "invoice_status", "invoice_item", "invoice_history")
ORIGIN = "https://svn.code.sf.net/p/plandora/code"
VERSION = {
    120: ("2012-05-08T18:32:04.957047Z", "version 1.11.2", "Ancienne version étiquetée dans le journal"),
    250: ("2014-10-14T17:12:56.913478Z", "Plandora demo version dump file", "Snapshot intermédiaire SVN"),
    348: ("2026-04-01T20:38:12.044741Z", "Replicate Table Notification fix", "Référence de l’étude obligatoire"),
    350: ("2026-11-12T13:13:49.075646Z", "STARTTLS adjustments", "Révision récente indiquée par le dépôt officiel"),
}
BASE = Path("code/plandora/reference/r348")
SOURCE = BASE / "mysql.sql"


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def csv_out(path, rows, fields=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows and not fields:
        raise ValueError(f"No schema available for {path}")
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields or list(rows[0]))
        writer.writeheader()
        writer.writerows({k: json.dumps(v, ensure_ascii=False) if isinstance(v,(dict,list,tuple)) else v
                          for k,v in row.items()} for row in rows)


def json_out(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


def normpath(path):
    return path.replace("\\","/").removeprefix(BASE.as_posix()+"/")


def schema_parse(root):
    # Use the established J1 DDL parser without calling its authoring entry point.
    sys.path.insert(0,str(root/"code/tools/schema"))
    from j1 import parse
    return parse


def fk_key(f):
    return (f["table"], tuple(f["columns"]), f["target"], tuple(f["target_columns"]))


def group(tables, scope, added):
    touched = set(tables)
    return "24+9" if touched & scope and touched & added else "24" if touched & scope else "+9" if touched & added else "outside/unknown"


def schema_outputs(root, out, scope, tables, fks):
    group_tables = set(ADDED)
    enlarged = scope | group_tables
    assert enlarged <= set(tables) and len(enlarged)==len(scope)+len(ADDED)
    out.mkdir(parents=True,exist_ok=True)
    for name, entries in [("scope-plus9.txt",ADDED),("scope-33.txt",tuple((root/"method/analysis/scope-tables.txt").read_text().split())+ADDED)]:
        (out/name).write_text("\n".join(entries)+"\n",encoding="utf-8")
    dependencies = []
    for fk in fks:
        pair={fk["table"],fk["target"]}
        if not pair & enlarged:
            continue
        edge_group = group(pair,scope,group_tables) if pair <= enlarged else "33/rest"
        dependencies.append(dict(fk,segment=edge_group))
    for name, selection in [("schema-plus9",group_tables),("schema-33",enlarged)]:
        json_out(out/(name+".json"),dict(revision="SVN r348", tables=[t for k,t in tables.items() if k in selection],
            foreign_keys=[f for f in dependencies if {f["table"],f["target"]}&selection]))
    csv_out(out/"schema-fk-boundaries.csv",dependencies)
    return dict(ddl_tables=len(tables),initial=len(scope),added=len(ADDED),enlarged=len(enlarged),
                outside=len(set(tables)-enlarged),fk_segments=dict(Counter(f["segment"] for f in dependencies)))


def access_outputs(root,out,scope,tables):
    enlarged=scope|set(ADDED)
    cols={name:{c["name"] for c in table["columns"]} for name,table in tables.items()}
    j2=root/"results/step-2"
    manual = read_csv(j2/"complementary/manual/J2_2_manual_detected_accesses.csv")
    candidates = read_csv(j2/"complementary/J2_2_additional_execution_candidates_TO_REVIEW.csv")
    literal_rows = read_csv(j2/"complementary/J2_2_sql_literal_table_candidates.csv")
    complexity = {r["query_id"]:r["heuristic_complexity"] for r in read_csv(j2/"statistics/J2_query_complexity_heuristic.csv")}
    historic=read_csv(j2/"logical-subschema/LSS_columns.csv")
    queries=read_csv(j2/"sqlinspect/J2_1_sqlinspect_detected_accesses.csv")
    xml_ids={q.attrib["id"] for q in ET.parse(j2/"sqlinspect/pandora-queries.xml").findall("Query")}
    assert all(r["query_id"] in xml_ids for r in queries)
    schema_json=json.loads((j2/"sqlinspect/pandora-schema.json").read_text(encoding="utf-8-sig"))
    assert schema_json
    taa=ET.parse(j2/"sqlinspect/pandora-taa.xml")
    evidence = defaultdict(list)
    alignment = defaultdict(list)
    candidates_by_site = defaultdict(list)
    sql_rows=[]; source_rows=[]; report_rows=[]; unknown=[]
    joins=[]
    method_cache={}
    report_sites={}

    def file_text(path):
        if path not in method_cache:
            source=(root/BASE/path).read_text(encoding="latin1")
            methods=[(source.count("\n",0,a)+1,source.count("\n",0,b)+1,n) for a,b,n in method_spans(source)] if path.endswith(".java") else []
            method_cache[path]=(source,methods,source.splitlines())
        return method_cache[path]

    def method(path,line):
        return next((name for a,b,name in reversed(file_text(path)[1]) if a<=line<=b),"")

    def row(id_,origin,path,start,end,call,role,sql,dynamic,raw="",reported="",reported_cols="",
            link=None, status="static SQL evidence", complexity_id=""):
        observed=sql_evidence(sql,cols)
        used, pairs, ambiguity, edges=observed
        assert 1<=start<=end<=len(file_text(path)[2]),(path,start,end)
        reported_set=set(filter(None,reported.lower().split(";")))
        claimed=sorted(reported_set-set(used))
        category=group(used,scope,set(ADDED))
        match=START.match(sql)
        result=dict(id=id_,revision="SVN r348",provenance=origin,path=(BASE/path).as_posix(),
            class_name=Path(path).stem if path.endswith(".java") else "",method=method(path,call or start),
            start_line=start,end_line=end,call_line=call,role=role,operation=match[1].upper() if match else "UNRESOLVED",
            scope_group=category,tables=used,columns=[".".join(p) for p in pairs],
            external_tables=sorted(set(used)-enlarged),tables_taa_raw=reported,columns_taa_raw=reported_cols,
            taa_only_tables=claimed,unresolved_columns=ambiguity,
            query=sql,source_fragments=raw,dynamic=dynamic,linked_preparation_line=link,
            complexity=complexity.get(complexity_id,""),status=status)
        for (_,a,b),tuples in edges:
            joins.append((result,a,b,tuples))
        return result

    for q in queries:
        path=normpath(q["file_path"])
        start,end=int(q["start_line"]),int(q["end_line"])
        raw=file_text(path)[2][end-1].strip()
        record=row("Q"+q["query_id"],"SQLInspect existing",path,start,end,end,"exported JDBC site / SQL variant",
            q["sql_text"],q["has_dynamic_fragments"].lower()=="true",raw,q["tables_sqlinspect"],q["columns_sqlinspect"],
            status="Exported variant. SQL lexical binding and TAA separated.",complexity_id=q["query_id"])
        if record["tables"] or record["tables_taa_raw"] or record["operation"]=="UNRESOLVED":
            sql_rows.append(record)
            alignment[normpath(q["file_path"]),end].append(record["id"])
    sql_by_id={q["id"]:q for q in sql_rows}
    for r in candidates+literal_rows:
        candidates_by_site[normpath(r["file_path"]),int(r.get("line") or r["start_line"])].append(r)
    manual_by_site={(normpath(r["file_path"]),int(r["line"])):r for r in manual}
    for path in sorted(p for p in (root/BASE).rglob("*") if p.is_file() and p.suffix.lower() in {".java",".jrxml",".sql",".jsp",".xml"}):
        rel=path.relative_to(root/BASE).as_posix()
        text=file_text(rel)[0]
        if path.suffix==".java":
            links={}
            for item in java_queries(text):
                if not item["sql"]:
                    if item["link"] in links:
                        links[item["link"]]["jdbc_exec_candidates"].append(item["call"])
                    continue
                record=row(f"C{len(source_rows)+1}","Complementary Java",rel,item["start"],item["end"],item["call"],
                    item["role"],item["sql"],item["dynamic"],item["fragments"],link=item["link"],
                    status="Source fragments; lexical reconstruction, branch and argument resolution partial")
                if not record["tables"]:
                    continue
                record["jdbc_exec_candidates"]=[]
                if item["api"]=="prepareStatement":
                    links[item["statement_start"]]=record
                source_rows.append(record)
        elif path.suffix in {".jrxml",".sql"}:
            for start,end,sql in report_queries(text,path.suffix):
                record=row(f"R{len(report_rows)+1}","JRXML query" if path.suffix==".jrxml" else "Seed report SQL",
                           rel,start,end,None,"template SQL" if path.suffix==".jrxml" else "stored SQL in distribution",
                           sql,bool(re.search(r'\$[PFX]|\?',sql)),
                           status="Text present. Runtime caller and deployed configuration require separate evidence.")
                report_rows.append(record)
                for n in range(start,end+1):
                    report_sites.setdefault((rel,n),[]).append(record["id"])
        if path.suffix in {".xml",".jsp"}:
            for n,line in enumerate(text.splitlines(),1):
                if re.search(r'\b(?:select.+from|insert\s+into|delete\s+from|update.+set)\b',line,re.I):
                    found,_,_,_=sql_evidence(line,cols)
                    if set(found)&enlarged:
                        unknown.append(dict(path=(BASE/rel).as_posix(),line=n,reason="SQL-like XML/JSP text, reachability unresolved",evidence=line.strip()))
    manual_rows=[]
    at_site = defaultdict(list)
    generic=list(alignment.get(("java/com/pandora/dao/DbQueryDAO.java",176),[]))
    for q in source_rows:
        path=normpath(q["path"])
        natural_sites=set(q["jdbc_exec_candidates"])|{q["call_line"]}
        q["same_call_export_ids"]=sorted({id_ for n in natural_sites for id_ in alignment.get((path,n),[])})
        # A site match need not mean an exact variant. Require whitespace-normalized SQL identity.
        norm=lambda x:re.sub(r"\s+"," ",x).strip()
        q["same_call_and_text_export_ids"]=[i for i in q["same_call_export_ids"] if norm(q["query"])==norm(sql_by_id[i]["query"])]
        q["manual_ids"]=[manual_by_site[path,n]["id"] for n in natural_sites if (path,n) in manual_by_site]
        for n in natural_sites:
            at_site[path,n].append(q["id"])
    for r in manual:
        path,line=normpath(r["file_path"]),int(r["line"])
        excerpt=file_text(path)[2][line-1].strip()
        links=at_site.get((path,line),[])+report_sites.get((path,line),[])
        manual_rows.append(dict(id=r["id"],revision="SVN r348",provenance="J2 manual",path=(BASE/path).as_posix(),class_name=Path(path).stem if path.endswith(".java") else "",
            method=method(path,line), start_line=line,end_line=line,call_line=line,role=r["kind"],
            sql_known=r["sql_known"],evidence=excerpt,linked_observations=links,
            same_site_sqlinspect=alignment.get((path,line),[]),
            same_site_heuristics=len(candidates_by_site[path,line]),
            status="Linked by source location" if links else "SQL/table attribution requires review"))
        if not links:
            unknown.append(dict(path=(BASE/path).as_posix(),line=line,reason="Manual location without linked reconstruction",evidence=excerpt))
    source_by_id={r["id"]:r for r in source_rows+report_rows}
    for p in (root/BASE).rglob("*.jasper"):
        if not p.with_suffix(".jrxml").is_file():
            unknown.append(dict(path=p.relative_to(root).as_posix(),line="",reason="Compiled Jasper without same-path JRXML; binary content not inventoried",evidence=""))
    for p in sorted((root/BASE).glob("*.jrxml")):
        assert p.is_file()
    analyzed=[r for r in sql_rows+source_rows+report_rows if set(r["tables"])&enlarged]
    for a in analyzed:
        # TAA can include every target column for INSERT/DELETE. The LSS uses lexical bindings only.
        for col in a["columns"]:
            evidence[col].append(a["id"])
    lss=[]
    historical={(r["table"],r["column"]):r for r in historic}
    confirmed_report={link for r in manual_rows if r["role"]=="jasper subreport" for link in r["linked_observations"]}
    table_access=[]
    for t in sorted(enlarged):
        for c in tables[t]["columns"]:
            key=t+"."+c["name"]
            ids=evidence[key]
            established=[i for i in ids if i.startswith("Q") or i in confirmed_report or
                         (i.startswith("C") and (source_by_id[i]["jdbc_exec_candidates"] or source_by_id[i]["manual_ids"]))]
            old=historical.get((t,c["name"]),{})
            lss.append(dict(table=t,column=c["name"],ddl_type=c["type"],ddl_line=c["line"],
                status="established static" if established else "candidate only" if ids else "not established",
                evidence_ids=ids,established_ids=established,historical_status=old.get("used",""),
                historical_example=old.get("example",""),primary_key=c["name"] in (tables[t]["primary_key"] or {}).get("columns",[])))
        table_access.append(dict(table=t,segment="24" if t in scope else "+9",
            sqlinspect_lexical_ids=[q["id"] for q in sql_rows if t in q["tables"]],
            sqlinspect_taa_ids=[q["id"] for q in sql_rows if t in q["tables_taa_raw"].lower().split(";")],
            java_ids=[q["id"] for q in source_rows if t in q["tables"]],
            report_ids=[q["id"] for q in report_rows if t in q["tables"]]))
    csv_out(out/"sqlinspect-observations.csv",[r for r in sql_rows if (set(r["tables"])|set(r["tables_taa_raw"].lower().split(";")))&enlarged])
    csv_out(out/"complementary-java.csv",[r for r in source_rows if set(r["tables"])&enlarged])
    csv_out(out/"report-sql.csv",report_rows)
    csv_out(out/"manual-locations.csv",manual_rows)
    csv_out(out/"unresolved.csv",unknown)
    csv_out(out/"lss-33.csv",lss)
    csv_out(out/"table-evidence.csv",table_access)
    reconciliation=[]
    for q in source_rows:
        if not set(q["tables"])&enlarged:
            continue
        reconciliation.append(dict(id=q["id"],path=q["path"],construction_start=q["start_line"],call=q["call_line"],
            candidate_jdbc_lines=q["jdbc_exec_candidates"],same_site_export_ids=q["same_call_export_ids"],same_site_same_text_ids=q["same_call_and_text_export_ids"],
            manual_ids=q["manual_ids"],downstream_generic_export_ids=generic if re.search(r'\.performQuery\(',q["source_fragments"]) else [],
            rule="Only matching call and text qualifies as variant overlap. Generic executor is a different layer."))
    csv_out(out/"reconciliation.csv",reconciliation)
    linked_source={}
    for r in source_rows:
        linked_source.setdefault(r["path"],[]).append((r["start_line"],r["end_line"],r["id"]))
    residual=[]
    name_pattern=re.compile(r"\b(?:"+"|".join(sorted(enlarged))+r")\b",re.I)
    sql_hint=re.compile(r"\b(?:select|from|join|update|delete|insert|into)\b",re.I)
    for rel, (_, _, lines) in sorted(method_cache.items()):
        if not rel.endswith(".java"):
            continue
        path=(BASE/rel).as_posix()
        for n,line in enumerate(lines,1):
            if not name_pattern.search(line) or '"' not in line or not sql_hint.search(line):
                continue
            anchors=[i for a,b,i in linked_source.get(path,[]) if a<=n<=b]
            if not anchors:
                residual.append(dict(path=path,line=n,method=method(rel,n),text=line.strip(),
                    status="Unlinked SQL-like literal candidate; may be a partial statement, comment, or duplicate"))
    csv_out(out/"unlinked-literal-candidates.csv",residual,["path","line","method","text","status"])
    # Count historical TAA, variant-level lexical and complementary construction in different strata.
    stats={}
    for label, selection in [("24",scope),("+9",set(ADDED)),("33",enlarged)]:
        taa_rows=[q for q in sql_rows if set(q["tables_taa_raw"].lower().split(";")) & selection]
        lexical=[q for q in sql_rows if set(q["tables"])&selection]
        comp=[q for q in source_rows if set(q["tables"])&selection]
        reports=[q for q in report_rows if set(q["tables"])&selection]
        stats[label]=dict(sqlinspect_taa_variants=len(taa_rows),sqlinspect_taa_sites=len({(q["path"],q["call_line"]) for q in taa_rows}),
            sqlinspect_lexical_variants=len(lexical),sqlinspect_lexical_sites=len({(q["path"],q["call_line"]) for q in lexical}),
            operations=dict(Counter(q["operation"] for q in lexical)),dynamic=sum(q["dynamic"] for q in lexical),
            files=dict(Counter(q["path"] for q in lexical)),complexity=dict(Counter(q["complexity"] for q in lexical)),
            complementary_constructions=len(comp),complementary_dynamic=sum(q["dynamic"] for q in comp),
            complementary_operations=dict(Counter(q["operation"] for q in comp)),
            complementary_preparations=sum(q["role"]=="construction + prepare" for q in comp),
            complementary_linked_jdbc_sites=len({(q["path"],line) for q in comp for line in q["jdbc_exec_candidates"]}),
            complementary_same_site_and_text=len([q for q in comp if set(q["same_call_and_text_export_ids"])&{r["id"] for r in lexical}]),
            report_texts=len(reports), table_references=dict(Counter(t for q in lexical for t in q["tables"] if t in selection)),
            lss_status=dict(Counter(r["status"] for r in lss if r["table"] in selection)))
    shared={q["id"] for q in sql_rows if group(q["tables"],scope,set(ADDED))=="24+9"}
    assert stats["33"]["sqlinspect_lexical_variants"]==stats["24"]["sqlinspect_lexical_variants"]+stats["+9"]["sqlinspect_lexical_variants"]-len(shared)
    variants=[]
    matched=defaultdict(list)
    for q in source_rows:
        for id_ in q["same_call_and_text_export_ids"]:
            matched[id_].append(q["id"])
    for q in analyzed:
        if q["id"].startswith("C") and q["same_call_and_text_export_ids"]:
            qualifying=[i for i in q["same_call_and_text_export_ids"] if set(sql_by_id[i]["tables"])&enlarged]
            if qualifying:
                continue
        variants.append(dict(representative_id=q["id"],provenance=q["provenance"],path=q["path"],line=q["call_line"] or q["start_line"],
            scope_group=q["scope_group"],operation=q["operation"],tables=q["tables"],columns=q["columns"],
            matched_complementary_sources=matched[q["id"]],query=q["query"],
            unit="Observed SQL text / reconstructed variant, not a count of physical executions"))
    csv_out(out/"consolidated-observations.csv",variants)
    json_out(out/"statistics.json",dict(perimeter=stats,lexical_variants_crossing=sorted(shared),raw_xml_variants=len(xml_ids),
        raw_taa_statements=len(taa.findall(".//Statement")),manual_total=len(manual),unresolved_manual=sum(not r["linked_observations"] for r in manual_rows),
        consolidated_records=len(variants),unlinked_literals=len(residual)))
    return lss, joins, analyzed, stats


def fk_evaluation(out, scope, tables, edges, declared):
    """Generate candidates from equality evidence and PK metadata, then unmask FK gold."""
    def normalized_type(table,column):
        return re.sub(r"\s+","",next(c["type"] for c in tables[table]["columns"] if c["name"]==column)).lower()
    predictions=defaultdict(set)
    for row,a,b,columns in edges:
        if not {a,b}<=scope or row["provenance"] in {"JRXML query","Seed report SQL"}:
            continue
        if re.search(r'\bor\b',row["query"],re.I):
            continue
        for src,target,mapping in [(a,b,columns),(b,a,{(y,x) for x,y in columns})]:
            key=(tables[target]["primary_key"] or {}).get("columns",[])
            source_options=[[x for x,y in mapping if y==col] for col in key]
            if not key or not all(len(options)==1 for options in source_options):
                continue
            src_tuple=tuple(options[0] for options in source_options)
            if len(set(src_tuple))!=len(key) or not all(normalized_type(src,x)==normalized_type(target,y) for x,y in zip(src_tuple,key)):
                continue
            predictions[src,src_tuple,target,tuple(key)].add((row["path"],row["start_line"],row["id"]))
    gold={fk_key(f):f for f in declared if {f["table"],f["target"]}<=scope}
    rows=[]
    for key in sorted(set(predictions)|set(gold)):
        src,columns,dst,target_cols=key
        f=gold.get(key)
        rows.append(dict(source_table=src,source_columns=columns,target_table=dst,target_columns=target_cols,
            classification="TP" if key in predictions and f else "FP relative to DDL" if key in predictions else "FN",
            ddl_constraint=f["constraint"] if f else "", ddl_line=f["start_line"] if f else "",
            evidence=sorted(predictions.get(key,[]))))
    csv_out(out/"fk-rediscovery.csv",rows)
    tp=len(set(predictions)&set(gold)); fp=len(predictions)-tp; fn=len(gold)-tp
    result=dict(universe="Directed, ordered table/column tuple pairs inside the historical 24 tables. Boundary excluded.",
        rule="Equality in a query scope without OR; match full destination PK ordered by PK, exact normalized types; try both orientations. FK declarations used only for evaluation.",
        limitations="No self-join inference. No runtime membership validation. Same-name and subset relationships alone are insufficient. FP means absent from DDL gold only.",
        tp=tp,fp=fp,fn=fn,precision=tp/(tp+fp) if tp+fp else None,recall=tp/(tp+fn) if tp+fn else None)
    json_out(out/"fk-rediscovery-metrics.json",result)
    return result


def history(root,out,parse,scope):
    inventory={}
    manifest=[]
    statistics=[]
    examples=[]
    for rev,(date,message,reason) in VERSION.items():
        src=BASE if rev==348 else Path(f"code/experiments/bonus-a/r{rev}")
        file=root/src/"mysql.sql"
        if not file.exists():
            manifest.append(dict(revision=rev,date_utc=date,message=message,reason=reason,url=f"{ORIGIN}/@{rev}",status="DDL acquisition missing",files=[]))
            continue
        _,tables,fks=parse((src/"mysql.sql").as_posix())
        selected={k:v for k,v in tables.items() if k in scope}
        fk_map={fk_key(f):f for f in fks if {f["table"],f["target"]}<=scope}
        inventory[rev]=(selected,fk_map)
        files=[]
        for path in sorted((root/src).rglob("*")) if rev!=348 else [file,root/src/"release.txt",*sorted((root/src/"java/com/pandora/dao").glob("*.java"))]:
            if path.is_file():
                # Hash the Git-normalised LF content (the committed blob), so the manifest holds on CRLF and LF checkouts.
                files.append(dict(path=path.relative_to(root).as_posix(),sha256=hashlib.sha256(path.read_bytes().replace(b"\r\n",b"\n")).hexdigest()))
        entries=[x for x in files if Path(x["path"]).name in {"TaskDAO.java","PlanningRelationDAO.java","ProjectDAO.java","DataAccess.java","InvoiceDAO.java","CostDAO.java"}]
        dao_paths={Path(x["path"]).name for x in entries}
        sample=list(root/x["path"] for x in entries)
        binds=0; prepares=0; linked=0; spans=0
        for path in sample:
            source=path.read_text(encoding="latin1")
            for record in java_queries(source):
                if record["sql"]:
                    spans+=1
                    if record["dynamic"] or record["fragments"].count("+")>1:
                        if rev!=348:
                            examples.append(dict(revision=rev,path=path.relative_to(root).as_posix(),line=record["start"],method=record["method"],excerpt=record["fragments"]))
            prepares+=len(re.findall(r"\.prepareStatement\s*\(",source))
            binds+=len(re.findall(r"\.set(?:String|Int|Long|Date|Timestamp|Null|Double|BigDecimal|Boolean|Float)\s*\(",source))
            linked+=len(re.findall(r"\.execute(?:Query|Update)?\s*\(",source))
        statistics.append(dict(revision=rev,ddl_tables=len(tables),scope_tables=len(selected),columns=sum(len(t["columns"]) for t in selected.values()),
            internal_fks=len(fk_map),dao_files=len(dao_paths),prepare_tokens=prepares,bind_tokens=binds,execute_tokens=linked,java_sql_spans=spans))
        manifest.append(dict(revision=rev,date_utc=date,message=message,reason=reason,url=f"{ORIGIN}/@{rev}",status="local reference snapshot" if rev==348 else "official SVN export, selected paths",
            ddl_sha256=hashlib.sha256(file.read_bytes().replace(b"\r\n",b"\n")).hexdigest(),files=files))
        # J1 parser labels its entire input r348. Replace those labels with the actual historical provenance.
        fk_items=[dict(f,revision=f"SVN r{rev}",repository_revision="") for f in fk_map.values()]
        json_out(out/f"inventory-r{rev}.json",dict(revision=rev,scope=sorted(scope),in_scope=selected,
                 absent=sorted(scope-set(selected)),internal_fks=fk_items))
    changes=[]
    for before,after in zip(sorted(inventory),sorted(inventory)[1:]):
        b,bk=inventory[before]; a,ak=inventory[after]
        def diff(kind,key,old,new,old_line=None,new_line=None):
            changes.append(dict(old_revision=before,new_revision=after,kind=kind,object=key,
                old=old,new=new,old_anchor=f"mysql.sql:{old_line}" if old_line else "",new_anchor=f"mysql.sql:{new_line}" if new_line else ""))
        for name in sorted(set(b)|set(a)):
            if name not in b or name not in a:
                diff("table",name,"present" if name in b else "absent","present" if name in a else "absent",
                     b.get(name,{}).get("start_line"),a.get(name,{}).get("start_line"))
                continue
            old_pk=b[name]["primary_key"] or {};new_pk=a[name]["primary_key"] or {}
            if old_pk.get("columns")!=new_pk.get("columns"):
                diff("primary key",name,old_pk.get("columns"),new_pk.get("columns"),old_pk.get("line"),new_pk.get("line"))
            bc={c["name"]:c for c in b[name]["columns"]};ac={c["name"]:c for c in a[name]["columns"]}
            for c in sorted(set(bc)|set(ac)):
                fields=("type","null_declaration","default_explicit")
                def signature(cmap):
                    return {k:cmap[c][k] for k in fields} if c in cmap else None
                if signature(bc)!=signature(ac):
                    diff("column",name+"."+c,signature(bc),signature(ac),bc.get(c,{}).get("line"),ac.get(c,{}).get("line"))
        for key in sorted(set(bk)|set(ak)):
            old=bk.get(key);new=ak.get(key)
            def spec(f):
                return (f["constraint"],f["actions_explicit"]) if f else None
            if spec(old)!=spec(new):
                diff("foreign key",str(key),spec(old),spec(new),(old or {}).get("start_line"),(new or {}).get("start_line"))
    json_out(out/"versions.json",manifest)
    csv_out(out/"statistics.csv",statistics)
    csv_out(out/"differences.csv",changes,["old_revision","new_revision","kind","object","old","new","old_anchor","new_anchor"])
    json_out(out/"differences.json",changes)
    if examples:
        csv_out(out/"dao-examples.csv",examples)
    chart(out/"schema-evolution.svg","Évolution du schéma / Schema evolution",
          [(f"r{x['revision']}   {x['scope_tables']} tables · {x['columns']} colonnes · {x['internal_fks']} FK",x["columns"]) for x in statistics])
    return statistics,len(changes)


def svg_text(svg,x,y,value,size=14):
    ET.SubElement(svg,"text",x=str(x),y=str(y),fill="#19304b",attrib={"font-size":str(size),"font-family":"sans-serif"}).text=value


def chart(path,title,rows):
    svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width="900",height=str(60+len(rows)*42))
    svg_text(svg,22,32,title,22)
    max_value=max((n for _,n in rows),default=1) or 1
    for i,(label,n) in enumerate(rows):
        y=63+i*42
        svg_text(svg,22,y,label)
        ET.SubElement(svg,"rect",x="22",y=str(y+6),width=str(round(850*n/max_value)),height="10",fill="#397c9b")
    ET.ElementTree(svg).write(path,encoding="utf-8",xml_declaration=True)


def lss_diagram(out,lss,fks):
    # Editable text matrix plus ordered FK register, with unsupported columns left to the CSV.
    by_table=defaultdict(list)
    for r in lss:
        if r["status"]=="established static":
            by_table[r["table"]].append(r["column"]+(" [PK]" if r["primary_key"] else ""))
    internal=[f for f in fks if f["table"] in by_table and f["target"] in by_table]
    cards=[]
    end=64
    for i,(name,columns) in enumerate(by_table.items()):
        x=24+(i%4)*324
        if i%4==0:
            y=end
        h=34+17*len(columns)
        end=max(end,y+h+16)
        cards.append((name,columns,x,y,h))
    height=end+65+22*len(internal)
    svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width="1320",height=str(height))
    ET.SubElement(svg,"rect",width="1320",height=str(height),fill="#f3f6fb")
    svg_text(svg,24,32,"LSS 33 · usages statiques établis / statically evidenced usage",22)
    svg_text(svg,24,52,"SVN r348 · périmètre proposé · validation pédagogique en attente",13)
    for name,columns,x,y,h in cards:
        ET.SubElement(svg,"rect",x=str(x),y=str(y),width="306",height=str(h),rx="5",fill="white",stroke="#7892ad")
        svg_text(svg,x+10,y+20,name,16)
        for i,col in enumerate(columns):
            svg_text(svg,x+10,y+38+i*17,col,12)
    svg_text(svg,24,end+24,"FK déclarées entre tables représentées / declared relationships",18)
    for i,f in enumerate(internal):
        svg_text(svg,24,end+46+i*22,f"{f['table']} ({', '.join(f['columns'])}) → {f['target']} ({', '.join(f['target_columns'])})   ·   mysql.sql:{f['start_line']}",13)
    ET.ElementTree(svg).write(out/"lss-33.svg",encoding="utf-8",xml_declaration=True)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root",type=Path,default=Path.cwd())
    cli.add_argument("--output",type=Path,default=Path("results"))
    args=cli.parse_args()
    root=args.root.resolve()
    output=(root/args.output).resolve()
    for protected in [root/BASE,root/"code/plandora/reference"]:
        if output==protected or protected in output.parents:
            cli.error("Output must be outside the reference")
    parse=schema_parse(root)
    scope=set((root/"method/analysis/scope-tables.txt").read_text().split())
    source,tables,fks=parse(SOURCE.as_posix())
    assert len(set(re.findall(r'^\s*create\s+table\s+(\w+)',source,re.I|re.M)))==len(tables)
    a=output/"bonus-a";b=output/"bonus-b";one=output/"step-1"/"completion";two=output/"step-2"/"completion"
    for target in [a,b,one,two]:
        target.mkdir(parents=True,exist_ok=True)
    counts=schema_outputs(root,b,scope,tables,fks)
    lss,joins,accesses,stats=access_outputs(root,b,scope,tables)
    ground=fk_evaluation(one,scope,tables,joins,fks)
    historical=history(root,a,parse,scope)
    csv_out(two/"lss-24-review.csv",[r for r in lss if r["table"] in scope])
    json_out(two/"scope-statistics.json",stats["24"])
    lss_diagram(b,lss,fks)
    chart(b/"extension-coverage.svg","Extension coûts et facturation / Cost and billing scope",
          [(t+"  ·  "+str(n)+" variantes SQLInspect avec table résolue",n) for t,n in
           [(t,stats["+9"]["table_references"].get(t,0)) for t in ADDED]])
    inventory=json.loads((root/"results/step-1/physical-schema/inventory.json").read_text(encoding="utf-8"))
    declared_internal=[f for f in fks if {f["table"],f["target"]}<=scope]
    boundary=[f for f in fks if len({f["table"],f["target"]}&scope)==1 and (f["table"] in scope)!=(f["target"] in scope)]
    assert {fk_key(f) for f in declared_internal}=={fk_key(f) for f in inventory["foreign_keys"]}
    assert {fk_key(f) for f in boundary}=={fk_key(f) for f in inventory["external_dependencies"]}
    for t in inventory["tables"]:
        assert t["primary_key"]==tables[t["name"]]["primary_key"]
        assert t["columns"]==tables[t["name"]]["columns"]
    diagrams=ET.parse(root/"results/step-1/physical-schema/j1-schemas.drawio")
    for page in diagrams.findall(".//diagram"):
        assert scope<={cell.get("id") for cell in page.findall(".//mxCell")}
    assert len(diagrams.findall(".//diagram"))==3
    mapping=read_csv(root/"results/step-1/conceptual-schema/table-mapping.csv")
    assert {r["table"] for r in mapping}==scope
    ref=root/BASE
    java=[p for p in (ref/"java").rglob("*.java")]
    size=dict(java_source_files=len(java),java_physical_lines=sum(len(p.read_bytes().splitlines()) for p in java),
              web_jsp_files=len(list((ref/"web").rglob("*.jsp"))),bundled_library_jars=len(list((ref/"lib").rglob("*.jar"))),
              jasper_templates=len(list(ref.rglob("*.jrxml"))),compiled_jasper=len(list(ref.rglob("*.jasper"))),
              scope="Physical Java lines under java, including blank/comment lines and any vendored source under java. Binary libraries and compiled reports counted separately. No inferred generated Java exclusion.")
    json_out(one/"application-size.json",size)
    dao_files=sorted((ref/"java/com/pandora/dao").glob("*.java"))
    needles=["prepareStatement","createStatement","'\" +"]
    text_counts=[]
    for path in dao_files:
        body=path.read_text(encoding="latin1")
        text_counts.append(dict(path=path.relative_to(root).as_posix(),physical_lines=len(body.splitlines()),
                               **{needle:body.count(needle) for needle in needles}))
    csv_out(output/"step-4"/"dao-text-counts.csv",text_counts)
    json_out(output/"step-4"/"quality-counts.json",dict(files=len(dao_files),
        metric="Literal substring occurrences including comments, not SQL statements or validated findings",
        token_counts={needle:sum(r[needle] for r in text_counts) for needle in needles},
        files_with_token={needle:sum(bool(r[needle]) for r in text_counts) for needle in needles},
        primary_key_lengths=dict(Counter(len(tables[t]["primary_key"]["columns"]) for t in scope)),
        null_declarations=dict(Counter(c["null_declaration"] or "unspecified" for t in scope for c in tables[t]["columns"]))))
    summary=dict(revision="SVN r348",schema=counts,j1=[len(scope),sum(len(tables[t]["columns"]) for t in scope),len(declared_internal),len(boundary)],
                 evaluation=ground,history=historical,statistics=stats,size=size)
    json_out(output/"technical-counts.json",summary)
    print(json.dumps({k:v for k,v in summary.items() if k!="statistics"},ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
