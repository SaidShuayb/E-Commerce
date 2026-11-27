import os
from pathlib import Path

import yaml

BASE_DIR = Path(__file__).resolve().parent.parent


def load_config(path=None) -> dict:
    p = Path(path) if path else BASE_DIR / "config.yaml"
    with open(p, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_env(path=None) -> dict:
    from dotenv import load_dotenv

    p = Path(path) if path else BASE_DIR / ".env"
    load_dotenv(p)
    return {
        "host": os.getenv("PGHOST", "10.20.9.24"),
        "port": int(os.getenv("PGPORT", "5434")),
        "database": os.getenv("PGDATABASE", "ml_t2_sales_ecom"),
        "user": os.getenv("PGUSER", "t2_student"),
        "password": os.getenv("PGPASSWORD", ""),
    }
