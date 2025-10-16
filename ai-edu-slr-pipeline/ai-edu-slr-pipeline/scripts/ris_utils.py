
import re, unicodedata
from pathlib import Path
def read_ris(path: Path):
    txt = path.read_text(encoding="utf-8", errors="ignore").replace("\r\n","\n").replace("\r","\n")
    if not re.search(r"\nER\s*-\s*\n\s*$", txt, flags=re.M):
        txt = txt.rstrip() + "\nER  - \n"
    blocks = [b for b in re.split(r"\nER\s*-\s*\n", txt, flags=re.M) if b.strip()]
    recs = []
    for b in blocks:
        d = {}; last=None
        for line in b.splitlines():
            m = re.match(r"^([A-Z0-9]{2})\s*-\s(.*)$", line)
            if not m:
                if last: d[last][-1] = (d[last][-1] + " " + line.strip()).strip(); continue
            tag, val = m.group(1), m.group(2).strip()
            d.setdefault(tag, []).append(val); last = tag
        recs.append(d)
    return recs
def write_ris(records, path: Path):
    with path.open("w", encoding="utf-8") as f:
        for d in records:
            ty = (d.get("TY") or ["JOUR"])[0]; f.write(f"TY  - {ty}\n")
            for tag in ("AU","A1","AF"):
                for v in d.get(tag, []):
                    if v.strip(): f.write(f"AU  - {v}\n")
            if d.get("TI"): f.write(f"TI  - {d['TI'][0]}\n")
            if d.get("SO"): f.write(f"SO  - {d['SO'][0]}\n")
            for t in ("PY","Y1","DA","DP"):
                if d.get(t):
                    m = re.search(r"\b(19|20)\d{2}\b", d[t][0])
                    if m: f.write(f"PY  - {m.group(0)}\n"); break
            for tg in ("DI","VL","IS","SP","EP","SN","AB","KW","UR"):
                for v in d.get(tg, []):
                    if v.strip():
                        if tg=="AB": f.write(f"AB  - {v}\n")
                        elif tg=="KW":
                            for kw in re.split(r"[;,]", v):
                                kw = kw.strip()
                                if kw: f.write(f"KW  - {kw}\n")
                        else: f.write(f"{tg}  - {v}\n")
            f.write("ER  - \n\n")
def norm_doi(s: str) -> str:
    return (s or "").lower().replace("https://doi.org/","").replace("http://doi.org/","").replace("doi:","").strip().strip("/")
def year_of(d: dict):
    for t in ("PY","Y1","DA","DP"):
        if d.get(t):
            m = re.search(r"\b(19|20)\d{2}\b", d[t][0])
            if m: return int(m.group(0))
    return None
def fold(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or ""); s = "".join(ch for ch in s if not unicodedata.combining(ch)); s = s.lower()
    s = re.sub(r"[^a-z0-9\-+&/#: ]+"," ", s)
    return re.sub(r"\s+"," ", s).strip()
def key_for(d: dict):
    doi = norm_doi((d.get("DI") or [""])[0] if d.get("DI") else "")
    if doi: return ("doi", doi)
    ti = (d.get("TI") or [""])[0].strip().lower(); yy = year_of(d) or ""
    return ("title_year", f"{ti}::{yy}")
