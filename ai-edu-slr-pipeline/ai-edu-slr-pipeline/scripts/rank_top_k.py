
import argparse, pandas as pd
from pathlib import Path
from scripts.ris_utils import read_ris, write_ris, year_of, key_for
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--classif", required=True)
    ap.add_argument("--k", type=int, default=50)
    ap.add_argument("--outdir", default="outputs/topK")
    args = ap.parse_args()
    df = pd.read_csv(args.classif)
    df["rq_sum"] = df[["RQ1_Pertinent","RQ2_Pertinent","RQ3_Pertinent","RQ4_Pertinent","RQ5_Pertinent"]].sum(axis=1)
    df["recency"] = df["Year"].fillna(0).apply(lambda y: max(0, int(y)-2017))
    df["score"] = df["rq_sum"]*2 + df["recency"]*0.2
    top = df.sort_values(["score","Year"], ascending=[False, False]).head(args.k)
    ris_path = Path(args.classif).parent.parent / "selected" / "selected_Q1.ris"
    recs = read_ris(ris_path)
    keys=set()
    for _,r in top.iterrows():
        ti=(r["Title"] or "").strip().lower(); yy=str(r["Year"] or "")
        keys.add(("title_year", f"{ti}::{yy}"))
    picked=[d for d in recs if key_for(d) in keys]
    outdir=Path(args.outdir); outdir.mkdir(parents=True, exist_ok=True)
    write_ris(picked, outdir/"top50_ranked.ris")
    print("Wrote topK:", len(picked))
if __name__=="__main__": main()
