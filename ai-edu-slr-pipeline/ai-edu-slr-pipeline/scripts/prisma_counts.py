
import argparse, csv, pandas as pd, re
from pathlib import Path
def count_ris(path): 
    txt = Path(path).read_text(encoding="utf-8", errors="ignore")
    return len(re.findall(r"^TY\s*-\s", txt, flags=re.M))
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-count", type=int, required=True)
    ap.add_argument("--merged", required=True)
    ap.add_argument("--selected", required=True)
    ap.add_argument("--union", required=True)
    ap.add_argument("--topk", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    dedup_removed = sum(1 for _ in csv.DictReader(open(args.merged, encoding="utf-8")))
    rows = [{
        "records_identified": args.raw_count,
        "duplicates_removed": dedup_removed,
        "records_screened": args.raw_count - dedup_removed,
        "records_excluded": max(0, (args.raw_count - dedup_removed) - count_ris(args.selected)),
        "full_text_assessed": count_ris(args.selected),
        "studies_included_synthesis": count_ris(args.topk),
        "union_candidates": count_ris(args.union)
    }]
    outp = Path(args.out); outp.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(outp, index=False)
    print("Wrote PRISMA:", outp.as_posix())
if __name__ == "__main__": main()
