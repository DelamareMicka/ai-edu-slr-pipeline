
import argparse, re, pandas as pd
from pathlib import Path
from scripts.ris_utils import read_ris, year_of, fold
PAT={
"r1_llm": r"\b(llm|large language model(s)?|chatgpt|gpt[- ]?(3\.5|4|3)|generative ai|gen ai|transformer(s)?)\b",
"r1_la": r"\blearning analytics|educational data mining|lak\b",
"r1_its": r"\bintelligent tutoring system(s)?\b|\bits\b",
"r1_xai": r"\bexplainable ai\b|\bxai\b|\binterpretable ai\b",
"r2_tutor": r"\btutor(ing)?\b|adaptive learning|personalized learning",
"r2_feedback": r"\bfeedback\b|assessment|auto(mated)? (scor|grad)ing|rubric(s)?|peer assessment",
"r2_content": r"\b(content|item|question|quiz|exercise) generation\b|generate(d|s|ing)? (text|content|questions?)|summari(s|z)(e|ing|ation)|lesson plan(s)?",
"r2_access": r"\baccessib(le|ility)\b|assistive|caption(ing)?|translation|\budl\b|universal design for learning",
"r3_models": r"\bblended learning|flipped classroom|(project|problem|inquiry)[- ]based learning|\bpbl\b|\bmooc(s)?\b|\bits\b",
"r3_explicit": r"\b(learning outcome(s)?|ilo(s)?)\b|rubric(s)?|\b(tla|teaching|learning) activit(y|ies)\b|constructive alignment",
"r4_plag": r"\bplagiarism|academic integrity|cheat(ing)?\b",
"r4_hallu": r"\bhallucination(s)?\b|\bfabrication(s)?\b",
"r4_privacy": r"\bprivacy|gdpr|data protection|consent\b",
"r4_bias": r"\bbias(es)?\b|fair(ness)?\b|discriminat(ion|ory)\b",
"r4_transp": r"\btransparen(cy|t)\b|explainab(le|ility)\b|accountab(le|ility)\b",
"r4_policy": r"\b(policy|governance|guideline(s)?|safeguard(s)?|mitigation)\b",
"r5_ilo": r"\b(learning outcome(s)?|ilo(s)?)\b",
"r5_assess": r"\bassessment|rubric(s)?\b",
"r5_activities": r"\b(teaching|learning) activit(y|ies)\b|\btla(s)?\b|\btask(s)?\b",
}
def ca_score(fx:str)->int:
    sc=0
    if re.search(PAT["r5_ilo"], fx): sc+=1
    if re.search(PAT["r5_assess"], fx): sc+=1
    if re.search(PAT["r5_activities"], fx): sc+=1
    return sc
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--in", dest="in_ris", required=True)
    ap.add_argument("--outdir", default="outputs/rq_classif_out")
    args=ap.parse_args()
    recs=read_ris(Path(args.in_ris)); rows=[]
    for d in recs:
        title=(d.get("TI") or [""])[0]; journal=(d.get("SO") or [""])[0]; yr=year_of(d)
        doi=(d.get("DI") or [""])[0] if d.get("DI") else ""
        blob=" ".join([title or "", " ".join(d.get("AB", [])), "; ".join(d.get("KW", []))])
        fx=fold(blob)
        r1 = int(bool(re.search(PAT["r1_llm"], fx) or re.search(PAT["r1_la"], fx) or re.search(PAT["r1_its"], fx) or re.search(PAT["r1_xai"], fx)))
        r2 = int(bool(re.search(PAT["r2_tutor"], fx) or re.search(PAT["r2_feedback"], fx) or re.search(PAT["r2_content"], fx) or re.search(PAT["r2_access"], fx)))
        r3 = int(bool(re.search(PAT["r3_models"], fx) or re.search(PAT["r3_explicit"], fx)))
        r4 = int(bool(re.search(PAT["r4_plag"], fx) or re.search(PAT["r4_hallu"], fx) or re.search(PAT["r4_privacy"], fx) or re.search(PAT["r4_bias"], fx) or re.search(PAT["r4_transp"], fx) or re.search(PAT["r4_policy"], fx)))
        ca = ca_score(fx); r5 = int(ca>=1)
        rows.append({"Year": yr, "Title": title, "Journal": journal, "DOI": doi,
                     "RQ1_Pertinent": r1, "RQ2_Pertinent": r2, "RQ3_Pertinent": r3,
                     "RQ4_Pertinent": r4, "RQ5_Pertinent": r5, "RQ5_CA_Score_0_3": ca})
    import pandas as pd; outdir=Path(args.outdir); outdir.mkdir(parents=True, exist_ok=True)
    df=pd.DataFrame(rows); df.to_csv(outdir/"rq_classification_matrix.csv", index=False)
    lab=df.copy(); lab.insert(0,"idx", range(1,len(df)+1)); lab["label"]=""; lab.to_csv(outdir/"labeling_template_reviews_primary.csv", index=False)
    print("Wrote:", (outdir/"rq_classification_matrix.csv").as_posix())
if __name__=="__main__": main()
