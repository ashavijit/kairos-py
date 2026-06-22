from kairos.security import (
    AuditEvent,
    CorsPolicy,
    CsrfTokenManager,
    FixedWindowRateLimiter,
    InMemoryAuditSink,
    RedisRateLimitStore,
    SecretSigner,
    SecurityHeadersPolicy,
)


def test_security_headers_policy_returns_headers() -> None:
    headers = SecurityHeadersPolicy().headers()

    assert headers["x-frame-options"] == "DENY"
    assert "content-security-policy" in headers


def test_cors_policy_returns_headers_for_allowed_origin() -> None:
    headers = CorsPolicy(allow_origins=("https://app.example",)).headers_for_origin(
        "https://app.example"
    )

    assert headers["access-control-allow-origin"] == "https://app.example"


def test_secret_signer_and_csrf_manager_verify_values() -> None:
    signer = SecretSigner("signing-key")
    signed = signer.sign("value")

    assert signer.unsign(signed) == "value"
    assert signer.unsign(f"{signed}x") is None

    manager = CsrfTokenManager("csrf-key")
    token = manager.generate("session-1")

    assert manager.verify("session-1", token)
    assert not manager.verify("session-2", token)


def test_fixed_window_rate_limiter_blocks_after_limit() -> None:
    limiter = FixedWindowRateLimiter(limit=2, window_seconds=60, clock=lambda: 1.0)

    assert limiter.check("client").allowed
    assert limiter.check("client").allowed
    assert not limiter.check("client").allowed


def test_redis_rate_limit_store_uses_atomic_increment_and_expiration() -> None:
    class FakeRedis:
        def __init__(self) -> None:
            self.values: dict[str, int] = {}
            self.expirations: dict[str, int] = {}

        def incr(self, key: str) -> int:
            self.values[key] = self.values.get(key, 0) + 1
            return self.values[key]

        def expire(self, key: str, seconds: int) -> object:
            self.expirations[key] = seconds
            return True

    redis = FakeRedis()
    limiter = FixedWindowRateLimiter(
        limit=1,
        window_seconds=60,
        clock=lambda: 1.0,
        store=RedisRateLimitStore(redis, prefix="test"),
    )

    first = limiter.check("client")
    second = limiter.check("client")

    assert first.allowed
    assert not second.allowed
    assert redis.values["test:client:0"] == 2
    assert redis.expirations["test:client:0"] == 61


def test_audit_sink_records_events() -> None:
    sink = InMemoryAuditSink()
    event = AuditEvent(action="login", actor_id="user-1", resource="session")

    sink.record(event)

    assert sink.events() == (event,)
