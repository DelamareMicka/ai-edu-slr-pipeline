
import argparse, json, os, time, requests
from pathlib import Path
from scripts.ris_utils import read_ris, write_ris, norm_doi, key_for
def jwrite(path: Path, obj): path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
def jread(path: Path): return json.loads(path.read_text(encoding="utf-8"))
def crossref_refs(doi: str, cache: Path, email: str, pause: float=0.3):
    key = cache / "cr_refs" / (doi.replace("/", "_") + ".json"); key.parent.mkdir(parents=True, exist_ok=True)
    if key.exists(): return jread(key)
    url = f"https://api.crossref.org/works/{doi}"
    r = requests.get(url, headers={"User-Agent": f"ai-edu-slr (+mailto:{email})"}, timeout=20); r.raise_for_status()
    data = r.json(); refs = data.get("message",{}).get("reference",[]) or []
    jwrite(key, refs); time.sleep(pause); return refs
def openalex_work(doi: str, cache: Path, pause: float=0.3):
    key = cache / "oa_work" / (doi.replace("/", "_") + ".json"); key.parent.mkdir(parents=True, exist_ok=True)
    if key.exists(): return jread(key)
    url = f"https://api.openalex.org/works/https://doi.org/{doi}"
    r = requests.get(url, timeout=20); r.raise_for_status()
    data = r.json(); jwrite(key, data); time.sleep(pause); return data
def openalex_cites(doi: str, cache: Path, pause: float=0.3, per_page: int=200, max_pages: int=3):
    w = openalex_work(doi, cache, pause); wid = w.get("id") or w.get("ids",{}).get("openalex")
    if not wid: return []
    wid = wid.split("/")[-1]
    items=[]; page=1
    while page<=max_pages:
        url = f"https://api.openalex.org/works?filter=cites:{wid}&per_page={per_page}&page={page}"
        r = requests.get(url, timeout=30); r.raise_for_status(); js=r.json()
        items.extend(js.get("results", []))
        if not js.get("results"): break
        page+=1; time.sleep(pause)
    key = cache / "oa_cites" / (doi.replace("/", "_") + ".json"); key.parent.mkdir(parents=True, exist_ok=True); jwrite(key, items)
    return items
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="in_ris", required=True)
    ap.add_argument("--email", required=True)
    ap.add_argument("--pause", type=float, default=0.3)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--cache", default="cache")
    args = ap.parse_args()
    in_ris = Path(args.in_ris); outdir = Path(args.outdir); outdir.mkdir(parents=True, exist_ok=True)
    cache = Path(args.cache); cache.mkdir(parents=True, exist_ok=True)
    recs = read_ris(in_ris); union=[]
    for d in recs:
        doi = norm_doi((d.get("DI") or [""])[0] if d.get("DI") else "")
        if not doi: continue
        refs = crossref_refs(doi, cache, email=args.email, pause=args.pause)
        for r in refs:
            if not r: continue
            out = {"TY":["JOUR"], "TI":[r.get("article-title") or r.get("journal-title") or ""], "SO":[r.get("journal-title") or "" ]}
            if r.get("DOI"): out["DI"] = [r["DOI"].lower()]
            union.append(out)
        items = openalex_cites(doi, cache, pause=args.pause)
        for it in items:
            out = {"TY":["JOUR"], "TI":[it.get("title") or ""], "SO":[(it.get("host_venue") or {}).get("display_name") or "" ]}
            if it.get("doi"): out["DI"] = [it["doi"].lower()]
            union.append(out)
    seen=set(); uniq=[]
    for d in union:
        k=key_for(d)
        if k in seen: continue
        seen.add(k); uniq.append(d)
    (Path("outputs/union")).mkdir(parents=True, exist_ok=True)
    write_ris(uniq, Path("outputs/union/candidates_union.ris"))
    print("Union size:", len(uniq))
if __name__ == "__main__": main()
