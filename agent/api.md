# Source map · fjell-lib-redis 0.1.0

Inspect `fjell_lib_redis`. Confirm the distribution and the loaded module belong to the same virtual environment.

## Start here

- [`RedisStore`](https://github.com/fjellgrunn/python-lib-redis/blob/749df86d9af0ac472f5f257607134589e9bbd438/src/fjell_lib_redis/__init__.py#L23) · declaration

Use a disposable client configured as in the store fixture. Check the result of a conditional change as well as the server TTL. A new client reading the winner is an independent check.

Use these anchors to inspect the declarations and the relevant examples in a single revision. A file path is a reference for reading source. It does not grant a supported deep import. Confirm argument and return types before editing the caller.

## Read a check before implementing

- [`test_store`](https://github.com/fjellgrunn/python-lib-redis/blob/749df86d9af0ac472f5f257607134589e9bbd438/tests/test_store.py#L42)
- [`test_races`](https://github.com/fjellgrunn/python-lib-redis/blob/749df86d9af0ac472f5f257607134589e9bbd438/tests/test_store.py#L77)
- [`test_ttl`](https://github.com/fjellgrunn/python-lib-redis/blob/749df86d9af0ac472f5f257607134589e9bbd438/tests/test_store.py#L103)
- [`test_rejects_misrouted_and_malformed_values`](https://github.com/fjellgrunn/python-lib-redis/blob/749df86d9af0ac472f5f257607134589e9bbd438/tests/test_store.py#L122)
- [`test_requires_bytes`](https://github.com/fjellgrunn/python-lib-redis/blob/749df86d9af0ac472f5f257607134589e9bbd438/tests/test_store.py#L141)

The [reference file](https://github.com/fjellgrunn/python-lib-redis/blob/749df86d9af0ac472f5f257607134589e9bbd438/tests/test_store.py) comes from `749df86d9af0ac472f5f257607134589e9bbd438`. Its SHA-256 is `6762bcf2734f1ab092826187e62610862b1c9f322cd32c1f59559266eb364f0a`. Compare the complete file at that commit with the recorded bytes if there is a version discrepancy.

## Catch the wrong result

Race two creates or replay a stale remove. Check one winner and no unintended deletion. Expire the copy and verify that the authority still holds the Item.

[Run the source checks](verify.md) · [Plan an integration](use.md)
