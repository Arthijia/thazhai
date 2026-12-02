import hashlib
from datetime import datetime, timezone

def make_hash(title, text):
    return hashlib.sha256(f"{title.strip()}\n{text.strip()}".encode("utf-8")).hexdigest()

def lock(title, text):
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    return {"title": title.strip(), "time": stamp, "hash": make_hash(title, text)}