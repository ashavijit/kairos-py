from kairos.cache import CacheKeyBuilder, CachePolicy, MemoryCacheStore, cached


def test_memory_cache_store_expires_values() -> None:
    now = 0.0
    store = MemoryCacheStore(clock=lambda: now)

    store.set("key", "value", ttl_seconds=1)
    assert store.get("key") == "value"

    now = 2.0
    assert store.get("key") is None


def test_cached_decorator_caches_sync_result() -> None:
    calls = 0
    store = MemoryCacheStore()

    @cached(store, policy=CachePolicy(ttl_seconds=60), namespace="test")
    def compute(value: int) -> int:
        nonlocal calls
        calls += 1
        return value * 2

    assert compute(2) == 4
    assert compute(2) == 4
    assert calls == 1


def test_cache_key_builder_escapes_separator() -> None:
    assert CacheKeyBuilder("ns").build("a:b", 1) == "ns:a_b:1"
