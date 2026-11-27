from sqlalchemy import create_engine

from .config import load_env

_engine = None


def get_engine():
    global _engine
    if _engine is None:
        env = load_env()
        _engine = create_engine(
            f"postgresql+psycopg2://"
            f"{env['user']}:{env['password']}@{env['host']}:{env['port']}/{env['database']}"
        )
    return _engine


def get_connection():
    return get_engine().connect()
