
import argparse, csv
from pathlib import Path
from scripts.ris_utils import read_ris
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="in_ris", required=True)
    ap.add_argument("--out", dest="out_csv", required=True)
    args = ap.parse_args()
    recs = read_ris(Path(args.in_ris))
    journals = {}
    for d in recs:
        j = (d.get("SO") or [""])[0].strip()
        if j: journals[j.lower()] = j
    Path(args.out_csv).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["journal_display","journal_key"])
        for k,v in sorted(journals.items(), key=lambda kv: kv[1].lower()):
            w.writerow([v, k])
    print("Wrote", args.out_csv, "journals:", len(journals))
if __name__ == "__main__": main()
