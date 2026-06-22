# ADR-009: Radix Tree HTTP Router and 100K Request Target

**Status:** Accepted

**Version:** 0.1.0

## Context

Kairos targets high-throughput backend services. Simple HTTP routes must be able to scale toward 100K requests/second in tuned multi-worker deployments. Request routing cannot rely on linear scans or repeated runtime reflection.

## Decision

Kairos HTTP routing uses a method-partitioned radix tree. Controller decorators are compiled into router nodes before serving requests.

## Rationale

Radix-tree lookup keeps route matching bounded by path depth instead of route count. Static routes are checked before parameter routes, and wildcard routes are terminal.

## Consequences

- Route conflicts are detected during registration.
- Route metadata is compiled at startup.
- Request-path code must remain benchmarked before stabilization.
