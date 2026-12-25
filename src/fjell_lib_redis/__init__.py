"""Point reads and guarded single-key writes using a synchronous redis-py client."""

from __future__ import annotations

from fjell_core import Conflict, Duplicate
from fjell_store_codec import StoreCodec
from fjell_types import Invalid, Item, Key, check
from fjell_validation import same_identity
from redis import Redis

__all__ = ["RedisStore"]

# Compare and mutate within one server operation. No client-side read/write gap.
_CHANGE = """
local body = redis.call("GET", KEYS[1])
if body ~= ARGV[1] then return 0 end
if #ARGV == 1 then return redis.call("DEL", KEYS[1]) end
redis.call("SET", KEYS[1], ARGV[2], "KEEPTTL")
return 1
"""


class RedisStore:
    """A caller-owned Redis connection and codec. Expiry only starts on create."""

    def __init__(self, client: Redis, codec: StoreCodec, *, ttl_ms: int | None = None) -> None:
        check(
            ttl_ms is None or (type(ttl_ms) is int and 1 <= ttl_ms <= 2147483647), "invalid TTL"
        )
        self._db = client
        self._codec = codec
        self._ttl = ttl_ms

    def get(self, key: Key) -> Item | None:
        value = self._db.get(self._codec.address(key).encode())
        if value is None:
            return None
        # Require raw bytes. Replacement-character decoding can conceal malformed UTF-8.
        if not isinstance(value, bytes):
            raise Invalid("a synchronous raw-byte Redis connection is required")
        try:
            text = value.decode("utf-8")
        except UnicodeDecodeError:
            raise Invalid("invalid UTF-8 in Redis record") from None
        return self._codec.unpack(text, key)

    def create(self, item: Item) -> None:
        packet = self._codec.pack(item)
        created = self._db.set(
            packet.address.encode(), packet.body.encode(), nx=True, px=self._ttl
        )
        if created is None or created is False:
            raise Duplicate
        check(created is True, "unexpected Redis response")

    def _change(self, expected: Item, replacement: Item | None) -> None:
        packet = self._codec.pack(expected)
        args = [packet.body.encode()]
        if replacement is not None:
            same_identity(expected, replacement)
            args.append(self._codec.pack(replacement).body.encode())
        result = self._db.eval(_CHANGE, 1, packet.address.encode(), *args)
        if result == 0:
            raise Conflict
        check(result == 1, "unexpected Redis response")

    def replace(self, expected: Item, replacement: Item) -> None:
        check(isinstance(replacement, Item), "full replacement required")
        self._change(expected, replacement)

    def remove(self, expected: Item) -> None:
        self._change(expected, None)
