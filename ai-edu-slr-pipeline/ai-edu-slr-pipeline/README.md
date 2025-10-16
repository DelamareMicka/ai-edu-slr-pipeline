
# AI-in-Education SLR Pipeline (2018–2025)

**End-to-end, reproducible pipeline** to go from ~4,194 raw records → dedup → journal/Q1 filtering →
snowballing (backward/forward) → union → ranking → **~50 articles** → VOSviewer-ready exports →
PRISMA counts → optional PDF fetch.

This repo mirrors the steps we iterated in chat. It ships runnable scripts and exact commands.

## Directory layout
```
ai-edu-slr-pipeline/
├─ scripts/                     # all Python scripts (pure-Python, no DB)
├─ data/
│  ├─ raw/                      # put your raw exports here (RIS/BIB/CSV)
│  ├─ journals_whitelist_from_selected.csv   # curated Q1 AI/Edu journals (generated/edited)
│  └─ .env.example              # API emails/keys for Unpaywall/OpenAlex/Crossref
├─ outputs/                     # all derived artifacts end up here
│  ├─ logs/
│  ├─ snowball_out/
│  ├─ union/
│  ├─ selected/
│  ├─ vosviewer/
│  └─ prisma/
└─ cache/                       # HTTP JSON cache for APIs
```
---

## Quickstart

### 0) Environment
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
copy data/.env.example .env   # set your email/API keys
```

### 1) Merge & deduplicate (from ~4,194 to uniques)
Put all raw exports into `data/raw/` (RIS and/or BibTeX):
```bash
python scripts/merge_and_dedup.py --in data/raw --out outputs/merged_allinone.ris --log outputs/logs/merge_log.csv
```

### 2) Filter by journal whitelist (Q1 AI/Edu) & remove MDPI
First, create/curate the whitelist (you can auto-extract from an initial selection or edit by hand):
```bash
# derive whitelist from a selected set (journal names to CSV)
python scripts/make_journal_whitelist.py --in outputs/merged_allinone.ris --out data/journals_whitelist_from_selected.csv
# or edit CSV manually (one journal name per line, case-insensitive)
```
Then filter:
```bash
python scripts/filter_allinone_to_selected.py   --in-ris outputs/merged_allinone.ris   --whitelist data/journals_whitelist_from_selected.csv   --remove-publisher "mdpi"   --out-ris outputs/selected/selected.ris   --log outputs/selected/selected_log.csv
```

### 3) (Optional) Snowballing from `selected.ris` (backward via Crossref, forward via OpenAlex)
```bash
python scripts/snowball_from_selected.py   --in outputs/selected/selected.ris   --email "$UNPAYWALL_EMAIL"   --pause 0.3   --outdir outputs/snowball_out   --cache cache
```
This writes `outputs/snowball_out/*` and a union `outputs/union/candidates_union.ris`.

### 4) Enrich & filter union by same whitelist (keep Q1 journals only)
```bash
python scripts/enrich_and_filter_union_q1.py   --in outputs/union/candidates_union.ris   --whitelist data/journals_whitelist_from_selected.csv   --outdir outputs/selected
# produces outputs/selected/selected_Q1.ris
```

### 5) Normalize 2018–2025 & classify vs RQs (RQ1..RQ5)
```bash
python scripts/classify_rqs_from_ris.py   --in outputs/selected/selected_Q1.ris   --outdir outputs/rq_classif_out
```

### 6) (Human-in-the-loop) Label reviews vs primary
Generate template → edit the `label` column (`review` or `paper`) → apply:
```bash
python scripts/apply_labels_split_ris.py   --ris outputs/selected/selected_Q1.ris   --labels outputs/rq_classif_out/labeling_template_reviews_primary.csv   --outdir outputs/split_from_labels
```

### 7) Rank & pick top ~50 (multi-criteria)
```bash
python scripts/rank_top_k.py   --classif outputs/rq_classif_out/rq_classification_matrix.csv   --k 50   --outdir outputs/topK
```
This creates `top50_ranked.ris` and VOSviewer-ready `vosviewer_ready_top50.ris`.

### 8) VOSviewer formatting
```bash
python scripts/format_for_vosviewer.py   --in outputs/topK/top50_ranked.ris   --out outputs/vosviewer/vosviewer_ready_top50.ris
```

### 9) PRISMA counts
```bash
python scripts/prisma_counts.py   --raw-count 4194   --merged outputs/logs/merge_log.csv   --selected outputs/selected/selected.ris   --union outputs/union/candidates_union.ris   --topk outputs/topK/top50_ranked.ris   --out outputs/prisma/PRISMA.csv
```

### 10) (Optional) Fetch PDFs (OA-first via Unpaywall, then Crossref TDM & OpenAlex)
```bash
python scripts/fetch_pdfs.py   --in outputs/vosviewer/vosviewer_ready_top50.ris   --outdir outputs/pdfs   --email "$UNPAYWALL_EMAIL"   --pause 0.5
```

---
## References / Specs
- PRISMA 2020 statement & checklist.
- VOSviewer: RIS support and file types.
- Unpaywall `best_oa_location` schema.
- Crossref REST & TDM links.
- OpenAlex Works API & `cites`/`cited_by` filters.
- SJR quartiles (Q1..Q4).
