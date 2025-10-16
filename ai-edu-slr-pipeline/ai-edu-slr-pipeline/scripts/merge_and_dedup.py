
import argparse, csv
from pathlib import Path
from scripts.ris_utils import read_ris, write_ris, key_for
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="indir", required=True)
    ap.add_argument("--out", dest="out_ris", required=True)
    ap.add_argument("--log", dest="log_csv", required=True)
    args = ap.parse_args()
    indir = Path(args.indir)
    recs = []
    for p in indir.glob("**/*.ris"):
        recs.extend(read_ris(p))
    seen=set(); out=[]; log=[]
    for d in recs:
        k=key_for(d)
        if k in seen: log.append({"dup_key": f"{k[0]}::{k[1]}", "title": (d.get("TI") or [''])[0]}); continue
        seen.add(k); out.append(d)
    Path(args.out_ris).parent.mkdir(parents=True, exist_ok=True); write_ris(out, Path(args.out_ris))
    Path(args.log_csv).parent.mkdir(parents=True, exist_ok=True)
    with open(args.log_csv,"w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f, fieldnames=["dup_key","title"]); w.writeheader(); w.writerows(log)
    print("Merged:", len(recs), "Unique:", len(out), "Dups:", len(log))
if __name__=="__main__": main()
