import requests, logging
from typing import Tuple
from rapidfuzz import fuzz
from .utils import jitter_delay, normalize_text, normalize_phone
from .config import Config
from .db import Database

KAKAO_KEYWORD_URL = "https://dapi.kakao.com/v2/local/search/keyword.json"

def kakao_search(cfg: Config, query: str, page: int = 1, size: int = 15):
    resp = requests.get(
        KAKAO_KEYWORD_URL,
        params={"query": query, "page": page, "size": size},
        headers={"Authorization": f"KakaoAK {cfg.kakao_rest_api_key}"},
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()

def try_match_phone(cfg: Config, name: str, region_hint: str) -> Tuple[str, str]:
    name_q = normalize_text(name + " " + region_hint)
    for page in range(1, 4):
        data = kakao_search(cfg, name_q, page=page, size=15)
        docs = data.get("documents", [])
        best = None
        best_score = 0
        for d in docs:
            cand_name = normalize_text(d.get("place_name", ""))
            score = fuzz.token_set_ratio(name, cand_name)
            if score > best_score:
                best = d
                best_score = score
        if best and best_score >= 70:
            phone = normalize_phone(best.get("phone", ""))
            place_url = best.get("place_url", "")
            if phone:
                return phone, place_url
        if data.get("meta", {}).get("is_end", True):
            break
        jitter_delay(cfg.kakao_min_delay, cfg.kakao_max_delay)
    return "", ""

def enrich_records(cfg: Config, db: Database, batch_size: int = 300) -> int:
    log = logging.getLogger("collector")
    updated = 0
    while True:
        rows = db.fetch_without_phone(limit=batch_size)
        if not rows:
            break
        for r in rows:
            name = r.get("name", "")
            region_hint = (r.get("road_address") or r.get("address") or "")[:40]
            phone, place_url = try_match_phone(cfg, name=name, region_hint=region_hint)
            if phone or place_url:
                r["phone"] = phone or r.get("phone", "")
                r["website_url"] = r.get("website_url") or place_url
                db.insert_or_update(r)
                updated += 1
            jitter_delay(cfg.kakao_min_delay, cfg.kakao_max_delay)
        log.info(f"Enrichment batch updated: {updated}")
    return updated
