# Naver + Kakao Local Business Collector (Compliant)

Collect business listings *compliantly* using:
- **Naver Local Search Open API** for discovery (name, address, coords, categories).
- **Kakao Local Search API** for enrichment (notably **phone** and `place_url` when available).

## Features
- CLI workflow with keyword × region discovery, pagination, and rate-limiting
- Dedupe by `(name, phone)` with fallback to `(name, road_address)`
- SQLite storage (default) and CSV/XLSX export
- Sensible delays and jitter (no proxy/IP games)
- Clear separation of discovery vs. enrichment (ToS-friendly)

## Setup

1. **Python**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Environment**
   - Copy `.env.example` → `.env`, then fill your keys:
     - `NAVER_CLIENT_ID`, `NAVER_CLIENT_SECRET` for Naver Local Search
     - `KAKAO_REST_API_KEY` for Kakao Local

3. **Run**
   ```bash
   python -m src.main              --keywords data/keywords.txt              --regions data/regions.txt              --output ./exports              --max-per-keyword 200
   ```

4. **Exports**
   - Produces `exports/businesses.csv` and `exports/businesses.xlsx`

## Notes (Compliance)
- Do **not** use internal Maps APIs or store map tiles/results.
- Respect each provider’s rate limits and ToS.
- Only follow **business’s own** website links and respect `robots.txt`.
- Document your data provenance and retention policy.

## Data Model (SQLite)
```sql
CREATE TABLE businesses(
  id INTEGER PRIMARY KEY,
  name TEXT,
  category TEXT,
  address TEXT,
  road_address TEXT,
  lat REAL, lon REAL,
  phone TEXT,
  source_naver_id TEXT,
  source_kakao_id TEXT,
  website_url TEXT,
  instagram_url TEXT,
  facebook_url TEXT,
  created_at TEXT,
  updated_at TEXT
);
```

## Typical workflow
1. Discover via Naver Local Search by `keyword + region` (paged).
2. Normalize names/addresses.
3. Enrich with Kakao Local (attempt phone & place_url match).
4. Dedupe and store.
5. Export reports.
