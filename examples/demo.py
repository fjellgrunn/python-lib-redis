import json
import os
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from fjell_store_codec import StoreCodec
from fjell_types import loads
from redis import Redis

from fjell_lib_redis import RedisStore

url = os.environ["FJELL_REDIS_URL"]
if urlsplit(url).hostname not in ("127.0.0.1", "localhost", "::1"):
    raise SystemExit("Use an isolated local Redis server")
fixtures = Path(__file__).resolve().parents[1] / "fixtures"
codec = StoreCodec(json.loads((fixtures / "cup.json").read_text()), uuid4().hex)
roster = codec.snapshot(loads((fixtures / "cup-items.json").read_text()))
current = next(row for row in roster if row.key.kt == "registration")
revision = current.with_fields(shirt=17)
with Redis.from_url(url, socket_timeout=5) as client:
    store = RedisStore(client, codec, ttl_ms=60000)
    store.create(current)
    store.replace(current, revision)
    updated = store.get(current.key)
    if updated != revision:
        raise RuntimeError("roster mismatch")
    print(json.dumps({"registration": updated.key.pk, "shirt": updated.to_dict()["shirt"]}))
    store.remove(updated)
