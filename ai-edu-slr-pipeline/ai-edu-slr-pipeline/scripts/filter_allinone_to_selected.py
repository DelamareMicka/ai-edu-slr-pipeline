
import argparse, csv
from pathlib import Path
from scripts.ris_utils import read_ris, write_ris
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in-ris", required=True)
    ap.add_argument("--whitelist", required=True)
    ap.add_argument("--remove-publisher", default="")
    ap.add_argument("--out-ris", required=True)
    ap.add_argument("--log", required=True)
    args = ap.parse_args()
    wl = set()
    with open(args.whitelist, encoding="utf-8") as f:
        for line in f:
            if not line.strip() or line.lower().startswith("journal"): continue
            parts = [p.strip() for p in line.strip().split(",")]
            key = (parts[1] if len(parts)>1 else parts[0]).lower()
            wl.add(key)
    recs = read_ris(Path(args.in_ris))
    out = []; log=[]
    for d in recs:
        j = (d.get("SO") or [""])[0].strip()
        pub = (d.get("PB") or [""])[0].strip().lower()
        if args.remove_publisher and args.remove_publisher.lower() in pub:
            log.append({"status":"removed_publisher","title": (d.get("TI") or [''])[0], "journal": j}); continue
        if j and j.lower() in wl: out.append(d)
        else: log.append({"status":"not_in_whitelist","title": (d.get("TI") or [''])[0], "journal": j})
    Path(args.out_ris).parent.mkdir(parents=True, exist_ok=True); write_ris(out, Path(args.out_ris))
    Path(args.log).parent.mkdir(parents=True, exist_ok=True)
    with open(args.log, "w", newline="", encoding="utf-8") as f:
        w=csv.DictWriter(f, fieldnames=["status","title","journal"]); w.writeheader(); w.writerows(log)
    print("Kept:", len(out), "Removed:", len(log))
if __name__ == "__main__": main()
