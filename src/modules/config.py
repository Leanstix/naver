import os
from dataclasses import dataclass

@dataclass
class Config:
    naver_client_id: str
    naver_client_secret: str
    kakao_rest_api_key: str
    naver_min_delay: float
    naver_max_delay: float
    kakao_min_delay: float
    kakao_max_delay: float
    db_path: str

    @classmethod
    def from_env(cls):
        return cls(
            naver_client_id=os.getenv("NAVER_CLIENT_ID", ""),
            naver_client_secret=os.getenv("NAVER_CLIENT_SECRET", ""),
            kakao_rest_api_key=os.getenv("KAKAO_REST_API_KEY", ""),
            naver_min_delay=float(os.getenv("NAVER_MIN_DELAY", "0.8")),
            naver_max_delay=float(os.getenv("NAVER_MAX_DELAY", "1.5")),
            kakao_min_delay=float(os.getenv("KAKAO_MIN_DELAY", "0.7")),
            kakao_max_delay=float(os.getenv("KAKAO_MAX_DELAY", "1.3")),
            db_path=os.getenv("DB_PATH", "./collector.sqlite3"),
        )
