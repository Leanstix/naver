import requests, logging
from typing import List
from .utils import jitter_delay, normalize_text
from .config import Config
from .db import Database

NAVER_LOCAL_URL = "https://openapi.naver.com/v1/search/local.json"

def naver_local_search(cfg: Config, query: str, start: int = 1, display: int = 5):
    resp = requests.get(
        NAVER_LOCAL_URL,
        params={"query": query, "start": start, "display": display},
        headers={
            "X-Naver-Client-Id": cfg.naver_client_id,
            "X-Naver-Client-Secret": cfg.naver_client_secret,
        },
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()

def discover_by_keywords_regions(cfg: Config, db: Database, keywords: List[str], regions: List[str], max_per_pair: int = 200) -> int:
    log = logging.getLogger("collector")
    inserted = 0
    for kw in keywords:
        for region in regions:
            q = f"{kw} {region}"
            log.info(f"[Naver] Discovering: {q}")
            start = 1
            while True:
                data = naver_local_search(cfg, q, start=start, display=5)
                items = data.get("items", [])
                if not items:
                    break
                for it in items:
                    # According to docs, 'telephone' may be empty in local search response.
                    rec = {
                        "name": normalize_text(it.get("title", "").replace("<b>", "").replace("</b>", "")),
                        "category": normalize_text(it.get("category", "")),
                        "address": normalize_text(it.get("address", "")),
                        "road_address": normalize_text(it.get("roadAddress", "")),
                        "lat": None,  # Naver local search doesn't return lat/lon
                        "lon": None,
                        "phone": "",  # to be enriched
                        "source_naver_id": normalize_text(it.get("link", "")),  # not a true id, but a stable link
                        "source_kakao_id": "",
                        "website_url": normalize_text(it.get("link", "")),
                        "instagram_url": "",
                        "facebook_url": "",
                    }
                    db.insert_or_update(rec)
                    inserted += 1
                if len(items) < 5 or start >= max_per_pair:
                    break
                start += 5
                jitter_delay(cfg.naver_min_delay, cfg.naver_max_delay)
    return inserted
