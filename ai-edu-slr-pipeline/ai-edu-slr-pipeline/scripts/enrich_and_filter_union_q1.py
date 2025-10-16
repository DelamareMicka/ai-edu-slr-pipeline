
import argparse
from pathlib import Path
from scripts.ris_utils import read_ris, write_ris
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="in_ris", required=True)
    ap.add_argument("--whitelist", required=True)
    ap.add_argument("--outdir", required=True)
    args = ap.parse_args()
    wl=set()
    with open(args.whitelist, encoding="utf-8") as f:
        for line in f:
            if not line.strip() or line.lower().startswith("journal"): continue
            parts=[p.strip() for p in line.strip().split(",")]
            key=(parts[1] if len(parts)>1 else parts[0]).lower()
            wl.add(key)
    recs=read_ris(Path(args.in_ris)); kept=[]
    for d in recs:
        j=(d.get("SO") or [""])[0].strip().lower()
        if j and j in wl: kept.append(d)
    outdir=Path(args.outdir); outdir.mkdir(parents=True, exist_ok=True)
    write_ris(kept, outdir/"selected_Q1.ris")
    print("Kept:", len(kept))
if __name__=="__main__": main()
