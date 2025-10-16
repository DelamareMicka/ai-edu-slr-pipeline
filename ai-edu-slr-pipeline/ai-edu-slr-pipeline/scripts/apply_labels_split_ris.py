
import argparse, pandas as pd
from pathlib import Path
from scripts.ris_utils import read_ris, write_ris
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ris", required=True)
    ap.add_argument("--labels", required=True)
    ap.add_argument("--outdir", default="outputs/split_from_labels")
    args = ap.parse_args()
    recs = read_ris(Path(args.ris))
    df = pd.read_csv(args.labels)
    if "idx" not in df or "label" not in df: raise SystemExit("CSV must include idx and label")
    lab = dict((int(r.idx), str(r.label).strip().lower()) for _, r in df.iterrows() if str(r.label).strip())
    buckets = {"review": [], "paper": [], "uncertain": []}
    for i, d in enumerate(recs, start=1):
        tag = lab.get(i, "")
        if tag.startswith("review"): buckets["review"].append(d)
        elif tag.startswith("paper") or tag.startswith("primary"): buckets["paper"].append(d)
        else: buckets["uncertain"].append(d)
    outdir = Path(args.outdir); outdir.mkdir(parents=True, exist_ok=True)
    write_ris(buckets["review"], outdir/"reviews_from_labels.ris")
    write_ris(buckets["paper"],  outdir/"primary_from_labels.ris")
    write_ris(buckets["uncertain"], outdir/"uncertain_from_labels.ris")
    print("reviews:", len(buckets["review"]), "primary:", len(buckets["paper"]), "uncertain:", len(buckets["uncertain"]))
if __name__ == "__main__": main()
