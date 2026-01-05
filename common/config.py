import os

def env(key: str, default: str = None) -> str:
    return os.getenv(key, default)
