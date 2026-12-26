"""Verify new evidence files and render the three SVGs using installed PyMuPDF."""
import argparse
import csv
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows=list(csv.DictReader(stream))
    assert rows and all(None not in row and None not in row.values() for row in rows),path
    return rows


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root",type=Path,default=Path.cwd())
    cli.add_argument("--results",type=Path,default=Path("results"))
    cli.add_argument("--render",action="store_true")
    args=cli.parse_args()
    root=args.root.resolve()
    out=(root/args.results).resolve()
    bonus=out/"bonus-b"
    step3=out/"step-3/completion"
    files=list((out/"bonus-a").glob("*"))+list(bonus.glob("*"))
    files+=list(step3.glob("*"))+list((out/"step-1/completion").glob("*"))+list((out/"step-2/completion").glob("*"))
    for path in files:
        if path.suffix==".json":
            json.loads(path.read_text(encoding="utf8"))
        elif path.suffix==".csv":
            csv_rows(path)
        elif path.suffix==".svg":
            ET.parse(path)
    stats=json.loads((bonus/"statistics.json").read_text(encoding="utf8"))
    raw=out/"technical-counts.json"
    t=json.loads(raw.read_text(encoding="utf8"))
    sample={r["table"]:r for r in csv_rows(bonus/"table-evidence.csv")}
    selection=set((bonus/"scope-plus9.txt").read_text().split())
    assert len(sample)==33 and len(selection)==9
    assert set(sample)==set((bonus/"scope-33.txt").read_text().split())
    assert all(json.loads(sample[k]["sqlinspect_lexical_ids"]) and json.loads(sample[k]["java_ids"]) for k in selection)
    assert stats["perimeter"]["33"]["sqlinspect_lexical_variants"]==stats["perimeter"]["24"]["sqlinspect_lexical_variants"]+stats["perimeter"]["+9"]["sqlinspect_lexical_variants"]-len(stats["lexical_variants_crossing"])
    lss=csv_rows(bonus/"lss-33.csv")
    assert len(lss)==len({(r["table"],r["column"]) for r in lss})
    indexes={}
    for name in ["sqlinspect-observations.csv","complementary-java.csv","report-sql.csv","manual-locations.csv"]:
        for r in csv_rows(bonus/name):
            assert r["id"] not in indexes,r["id"]
            indexes[r["id"]]=r
    source_cache={}
    for r in indexes.values():
        file=r["path"]
        if file not in source_cache:
            source_cache[file]=(root/file).read_text(encoding="latin1").splitlines()
        assert 1<=int(r["start_line"])<=int(r["end_line"])<=len(source_cache[file]),r["id"]
    for r in lss:
        all_ids=set(json.loads(r["evidence_ids"]))
        established=set(json.loads(r["established_ids"]))
        assert established<=all_ids
        assert r["status"]==("established static" if established else "candidate only" if all_ids else "not established")
        for id_ in all_ids:
            assert r["table"]+"."+r["column"] in json.loads(indexes[id_]["columns"]),id_
    registry=csv_rows(step3/"canonical-scenarios.csv")
    canonical={r["id"] for r in registry if r["canonical_status"]=="retained"}
    assert len(canonical)>=10
    assert all((root/r["historical_sheet"]).is_file() for r in registry)
    matrix=csv_rows(step3/"impact-matrix.csv")
    for r in matrix:
        p=r["chemin_source"]
        if p not in source_cache:
            source_cache[p]=(root/p).read_text(encoding="latin1").splitlines()
        start,end=map(int,r["lignes_source"].split("-"))
        assert r["preuve"]=="\n".join(source_cache[p][start-1:end]),(p,start,end)
    for sid in canonical:
        assert any(r["scenario_id"]==sid and r["méthode"] and r["chemin_source"].endswith(".java") for r in matrix)
        assert next(int(r["matrix_rows"]) for r in registry if r["id"]==sid)==sum(r["scenario_id"]==sid for r in matrix)
    history=json.loads((out/"bonus-a/versions.json").read_text(encoding="utf8"))
    assert len({r["revision"] for r in history if r["files"]})>=3
    for r in history:
        for f in r["files"]:
            assert hashlib.sha256((root/f["path"]).read_bytes().replace(b"\r\n",b"\n")).hexdigest()==f["sha256"],f["path"]
    assert t["schema"]["ddl_tables"]==t["schema"]["enlarged"]+t["schema"]["outside"]
    fk=csv_rows(out/"step-1/completion/fk-rediscovery.csv")
    assert sum(r["classification"] in ("TP","FN") for r in fk)==t["j1"][2]
    if args.render:
        import fitz
        images=[out/"bonus-a/schema-evolution.svg",bonus/"extension-coverage.svg",bonus/"lss-33.svg"]
        for path in images:
            with fitz.open(path) as doc:
                page=doc[0]
                rect=page.rect
                assert page.get_text().strip() and rect.width>0 and rect.height>0
                for block in page.get_text("blocks"):
                    x0,y0,x1,y1=block[:4]
                    assert 0<=x0<=x1<=rect.width and 0<=y0<=y1<=rect.height,(path,block[:5])
                page.get_pixmap().save(path.with_suffix(".png"))
    print(f"Validated {len(indexes)} observation IDs, {len(lss)} LSS columns, {len(matrix)} J3 rows, {len(canonical)} distinct scenarios and {len(history)} historical manifests")


if __name__=="__main__":
    main()
