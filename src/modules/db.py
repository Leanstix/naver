import sqlite3, time
from pathlib import Path
from typing import Dict, Any, List, Optional

SCHEMA = '''
CREATE TABLE IF NOT EXISTS businesses(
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
CREATE INDEX IF NOT EXISTS idx_business_name ON businesses(name);
CREATE INDEX IF NOT EXISTS idx_business_phone ON businesses(phone);
'''

class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    def connect(self):
        return sqlite3.connect(self.db_path)

    def reset(self):
        if Path(self.db_path).exists():
            Path(self.db_path).unlink()
        self.ensure()

    def ensure(self):
        with self.connect() as con:
            con.executescript(SCHEMA)

    def insert_or_update(self, rec: Dict[str, Any]) -> int:
        # Dedup by (name, phone) then fallback (name, road_address)
        with self.connect() as con:
            cur = con.cursor()
            if rec.get("phone"):
                cur.execute(
                    "SELECT id FROM businesses WHERE name=? AND phone=?",
                    (rec.get("name"), rec.get("phone"))
                )
                row = cur.fetchone()
                if row:
                    rec["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
                    self._update(con, row[0], rec)
                    return row[0]
            # fallback by name + road_address
            cur.execute(
                "SELECT id FROM businesses WHERE name=? AND road_address=?",
                (rec.get("name"), rec.get("road_address"))
            )
            row = cur.fetchone()
            if row:
                rec["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
                self._update(con, row[0], rec)
                return row[0]
            # else insert
            rec.setdefault("created_at", time.strftime("%Y-%m-%d %H:%M:%S"))
            rec.setdefault("updated_at", rec["created_at"])
            cols = list(rec.keys())
            vals = [rec[k] for k in cols]
            sql = f"INSERT INTO businesses({','.join(cols)}) VALUES({','.join(['?']*len(cols))})"
            cur.execute(sql, vals)
            con.commit()
            return cur.lastrowid

    def _update(self, con, row_id: int, rec: Dict[str, Any]):
        cols = [k for k in rec.keys() if k not in ("id",)]
        sets = ",".join([f"{k}=?" for k in cols])
        vals = [rec[k] for k in cols]
        vals.append(row_id)
        con.execute(f"UPDATE businesses SET {sets} WHERE id=?", vals)
        con.commit()

    def fetch_without_phone(self, limit: int = 500) -> List[Dict[str, Any]]:
        with self.connect() as con:
            con.row_factory = sqlite3.Row
            cur = con.cursor()
            cur.execute("SELECT * FROM businesses WHERE (phone IS NULL OR phone='') LIMIT ?", (limit,))
            rows = cur.fetchall()
            return [dict(r) for r in rows]

    def all(self) -> List[Dict[str, Any]]:
        with self.connect() as con:
            con.row_factory = sqlite3.Row
            cur = con.cursor()
            cur.execute("SELECT * FROM businesses")
            rows = cur.fetchall()
            return [dict(r) for r in rows]
