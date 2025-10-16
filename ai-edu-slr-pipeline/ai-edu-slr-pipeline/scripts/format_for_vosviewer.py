
import argparse
from pathlib import Path
from scripts.ris_utils import read_ris, write_ris
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="in_ris", required=True)
    ap.add_argument("--out", dest="out_ris", required=True)
    args = ap.parse_args()
    recs = read_ris(Path(args.in_ris))
    write_ris(recs, Path(args.out_ris))
    print("Formatted:", args.out_ris)
if __name__ == "__main__": main()
