import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
from urllib.parse import urlsplit
from uuid import uuid4

import pytest
from fjell_core import Conflict, Duplicate, Store, copy_verified
from fjell_store_codec import StoreCodec
from fjell_types import Invalid, loads
from redis import Redis
from redis.exceptions import ResponseError

from fjell_lib_redis import RedisStore

fix = Path(__file__).resolve().parents[1] / "fixtures"
domain = json.loads((fix / "ledger.json").read_text())
rows = loads((fix / "ledger-items.json").read_text())
entry = rows[2]
changed = entry.with_fields(category="adjustment")


@pytest.fixture()
def env():
    url = os.environ["FJELL_REDIS_URL"]
    assert urlsplit(url).hostname in ("127.0.0.1", "localhost", "::1")
    db = Redis.from_url(url, socket_timeout=5)
    scope = "a" + uuid4().hex
    c = StoreCodec(domain, scope)
    d = StoreCodec(domain, scope.upper())
    try:
        yield db, c, d
    finally:
        for codec in (c, d):
            for row in rows:
                db.delete(codec.address(row.key))
        db.close()


def test_store(env):
    db, c, d = env
    store: Store = RedisStore(db, c)
    other = RedisStore(db, d)
    assert store.get(entry.key) is None
    for row in rows:
        store.create(row)
        assert store.get(row.key) == row
        assert other.get(row.key) is None
    with pytest.raises(Duplicate):
        store.create(changed)
    assert copy_verified(store, other, entry.key)
    assert not copy_verified(store, other, entry.key)
    with pytest.raises(Invalid):
        store.replace(entry, rows[3])
    with pytest.raises(Invalid):
        store.replace(entry, None)
    with pytest.raises(ValueError):
        store.replace(entry, entry.with_fields(extra=True))
    assert store.get(entry.key) == entry
    store.replace(entry, changed)
    with pytest.raises(Conflict):
        store.remove(entry)
    with pytest.raises(Conflict):
        store.replace(entry, changed)
    assert store.get(entry.key) == changed
    assert other.get(entry.key) == entry
    store.remove(changed)
    assert store.get(entry.key) is None
    with pytest.raises(Conflict):
        store.replace(changed, entry)
    with pytest.raises(Conflict):
        store.remove(entry)


def test_races(env):
    db, c, _ = env
    store = RedisStore(db, c)

    def race(action, error, prefix):
        gate = Barrier(6)

        def run(i):
            gate.wait(timeout=10)
            try:
                row = entry.with_fields(category=prefix + str(i))
                action(row)
                return row
            except error:
                return None

        with ThreadPoolExecutor(max_workers=6) as pool:
            winners = list(filter(None, pool.map(run, range(6))))
        assert len(winners) == 1
        assert store.get(entry.key) == winners[0]
        return winners[0]

    initial = race(store.create, Duplicate, "op")
    race(lambda row: store.replace(initial, row), Conflict, "revision")


def test_ttl(env):
    db, c, _ = env
    for ttl in (0, -1, False, 2147483648, 1.5):
        with pytest.raises(Invalid):
            RedisStore(db, c, ttl_ms=ttl)
    store = RedisStore(db, c, ttl_ms=60000)
    key = c.address(entry.key)
    store.create(entry)
    ttl = db.pttl(key)
    assert 0 < ttl <= 60000
    db.pexpire(key, 30000)
    store.replace(entry, changed)
    assert 0 < db.pttl(key) <= 30000
    db.pexpire(key, 0)
    assert store.get(entry.key) is None
    with pytest.raises(Conflict):
        store.replace(changed, entry)


def test_rejects_misrouted_and_malformed_values(env):
    db, c, d = env
    store = RedisStore(db, c)
    key = c.address(entry.key)
    for raw in [d.pack(entry).body, c.pack(rows[3]).body, b"\xff", b"{}", b""]:
        db.set(key, raw)
        with pytest.raises(Invalid):
            store.get(entry.key)
        with pytest.raises(Conflict):
            store.remove(entry)
        with pytest.raises(Duplicate):
            store.create(entry)
        assert db.get(key) == (raw if isinstance(raw, bytes) else raw.encode())
    db.delete(key)
    db.lpush(key, "value")
    with pytest.raises(ResponseError):
        store.get(entry.key)


def test_requires_bytes(env):
    db, c, _ = env
    RedisStore(db, c).create(entry)
    with (
        Redis.from_url(os.environ["FJELL_REDIS_URL"], decode_responses=True) as decoded,
        pytest.raises(Invalid),
    ):
        RedisStore(decoded, c).get(entry.key)
