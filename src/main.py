import argparse, os, time, json
from pathlib import Path
from dotenv import load_dotenv

from .modules.config import Config
from .modules.db import Database
from .modules.discovery_naver import discover_by_keywords_regions
from .modules.enrich_kakao import enrich_records
from .modules.exporter import export_all
from .modules.utils import setup_logging

def parse_args():
    p = argparse.ArgumentParser(description="Compliant Naver+Kakao collector")
    p.add_argument("--keywords", required=True, help="Path to keywords.txt (one per line)")
    p.add_argument("--regions", required=True, help="Path to regions.txt (one per line)")
    p.add_argument("--output", default="./exports", help="Directory for CSV/XLSX export")
    p.add_argument("--max-per-keyword", type=int, default=200, help="Discovery cap per (keyword, region)")
    p.add_argument("--reset-db", action="store_true", help="Drop & recreate tables")
    return p.parse_args()

def main():
    load_dotenv()
    log = setup_logging()
    args = parse_args()

    cfg = Config.from_env()
    db = Database(cfg.db_path)
    if args.reset_db:
        log.warning("Resetting DB...")
        db.reset()
    else:
        db.ensure()

    # Read lists
    keywords = Path(args.keywords).read_text(encoding="utf-8").splitlines()
    regions = Path(args.regions).read_text(encoding="utf-8").splitlines()
    keywords = [k.strip() for k in keywords if k.strip()]
    regions = [r.strip() for r in regions if r.strip()]

    # 1) Discovery
    log.info("Starting discovery via Naver Local Search...")
    discovered = discover_by_keywords_regions(
        cfg=cfg, db=db, keywords=keywords, regions=regions, max_per_pair=args.max_per_keyword
    )
    log.info(f"Discovery done. New candidates inserted: {discovered}")

    # 2) Enrich with Kakao
    log.info("Starting enrichment via Kakao Local...")
    enriched = enrich_records(cfg=cfg, db=db)
    log.info(f"Enrichment done. Records updated with phone/place_url: {enriched}")

    # 3) Export
    outdir = Path(args.output)
    outdir.mkdir(parents=True, exist_ok=True)
    export_all(db=db, outdir=outdir)
    log.info(f"Export complete. Files saved under: {outdir.resolve()}")

if __name__ == "__main__":
    main()
