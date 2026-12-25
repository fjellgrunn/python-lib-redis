[![Fjell · Python · Redis](docs/cover.jpg)](https://getfjell.com/)

# Fjell Redis for Python

**Does the caller know the complete key and need a conditional edit?** A roster screen can cache registration zero for one team season and change a shirt only if the cached record still matches the one it showed. One Redis command decides each outcome.

[Runnable example](examples/demo.py) · [Agent instructions](AGENTS.md) · [Playbooks](docs/playbooks.md) · [Fjell field guide](https://getfjell.com/)

## Run the example

This is a v0.1.0 source project. Start in a clean checkout with Python 3.11+ in a virtual environment.
Run an isolated local Redis instance with scripting and `KEEPTTL` support. CI uses Redis 8 on a dynamically assigned port. The commands below assume a disposable server on port 6379. Tests use private synthetic scopes and never flush the database.

```sh
export FJELL_REDIS_URL=redis://127.0.0.1:6379
python -m pip install . && python examples/demo.py
```

The example updates registration zero to shirt 17, reads it back and removes only its own matching record.

```python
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
```

## When to use it

Use RedisStore for a direct read, create-if-absent, compare-and-replace or compare-and-remove of one full Item. Each command uses one key and preserves the complete parent coordinate. Writes compare the original canonical body including its events and references.

For listing children, use MongoDB or SQL. For an immutable historical report, use a snapshot store. A cache with eviction or expiry cannot establish that a customer record has ceased to exist.

## Single-key behavior

| Call | Redis operation | Result |
| --- | --- | --- |
| `get` | `GET` and a strict UTF-8 and address check | Complete Item or absence. Invalid bytes fail. |
| `create` | `SET … NX` with optional `PX` | Duplicate on an occupied address. No replacement. |
| `replace` | Lua compares the original bytes, then `SET … KEEPTTL` | Conflict if missing, expired or different. Never moves a key. |
| `remove` | Lua compares the original bytes, then `DEL` | Conditional hard delete of this key only. |

The [codec](https://github.com/fjellgrunn/python-store-codec) scopes every address. Set a TTL of 1–2,147,483,647 milliseconds on creation or omit it for no expiry. A read or replacement leaves the expiry deadline alone. A value changed away and back to the exact original bytes compares equal. Add a monotone domain revision if that matters to the business.

Use a direct connection to the Redis primary, without client-side caching or key prefix rewriting. The application owns credentials, connection lifecycle, timeout, retry settings and access policy. Authorize before deriving a scope, use the driver's ordinary UTF-8 byte representation, restrict access to the intended keys and protect connections outside the loopback lab. A returned error after a lost response can have an unknown write outcome. Never assume a cross-key transaction, durability, parent existence, or atomicity across databases. The store neither scans keys nor performs automatic retries.

## Verify a change

```sh
export FJELL_REDIS_URL=redis://127.0.0.1:6379
python -m pip install -e '.[dev]'
python -m pip check && ruff check src tests && ruff format --check src tests
mypy src && python -m pytest && python examples/demo.py && python -m build
```

Use the pinned revisions in this repository. See the [playbooks](docs/playbooks.md)
for failure cases and the [Apache 2.0 license](LICENSE) for terms.
