
import argparse, os, time, requests, re
from pathlib import Path
from urllib.parse import quote
from scripts.ris_utils import read_ris, norm_doi
def try_unpaywall(doi: str, email: str):
    url = f"https://api.unpaywall.org/v2/{quote(doi)}?email={email}"
    r = requests.get(url, timeout=20)
    if r.status_code != 200: return None
    js = r.json()
    loc = js.get("best_oa_location") or js.get("first_oa_location")
    if not loc: return None
    return loc.get("url_for_pdf") or loc.get("url")
def try_crossref_tdm(doi: str, email: str):
    hdr = {"Accept": "application/pdf", "User-Agent": f"ai-edu-slr (+mailto:{email})"}
    r = requests.get(f"https://doi.org/{doi}", headers=hdr, allow_redirects=True, timeout=25)
    if r.status_code==200 and r.headers.get("Content-Type","").lower().startswith("application/pdf"):
        return r.url
    return None
def try_openalex(doi: str):
    r = requests.get(f"https://api.openalex.org/works/https://doi.org/{doi}", timeout=20)
    if r.status_code!=200: return None
    js = r.json()
    loc = js.get("primary_location") or {}
    pdf = (loc.get("pdf_url") or (loc.get("source") or {}).get("pdf_url")) if isinstance(loc, dict) else None
    if not pdf:
        for L in (js.get("locations") or []):
            if L.get("pdf_url"): pdf = L["pdf_url"]; break
    return pdf
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="in_ris", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--email", required=True)
    ap.add_argument("--pause", type=float, default=0.5)
    args = ap.parse_args()
    outdir = Path(args.outdir); (outdir/"_pdfs").mkdir(parents=True, exist_ok=True)
    ris = read_ris(Path(args.in_ris))
    log = []
    for d in ris:
        doi = norm_doi((d.get("DI") or [""])[0] if d.get("DI") else "")
        title = (d.get("TI") or [""])[0]
        hit = None
        if doi:
            hit = try_unpaywall(doi, args.email)
            if not hit: hit = try_crossref_tdm(doi, args.email)
            if not hit: hit = try_openalex(doi)
        if hit:
            fn = re.sub(r"[^a-z0-9]+","-", (title or "paper").lower()).strip("-")[:120] + ".pdf"
            dest = outdir/"_pdfs"/fn
            try:
                r = requests.get(hit, timeout=60)
                if r.status_code==200 and r.headers.get("Content-Type","").lower().startswith("application/pdf"):
                    dest.write_bytes(r.content); status="ok"
                else:
                    status="bad_content_type"
            except Exception as e:
                status=f"error:{type(e).__name__}"
        else:
            status="not_found"
        log.append({"title": title, "doi": doi, "status": status, "url": hit or ""})
        time.sleep(args.pause)
    import pandas as pd
    pd.DataFrame(log).to_csv(outdir/"pdf_fetch_log.csv", index=False)
    print("Done. OK:", sum(1 for r in log if r['status']=='ok'), "Total:", len(log))
if __name__ == "__main__": main()
