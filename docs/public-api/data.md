# Data

Public API version: `0.1.0`.

Data APIs provide baseline repository, unit-of-work, migration, and adapter descriptors.
Production database drivers are intentionally optional.

## Repository

```python
from kairos.data import InMemoryRepository


repository = InMemoryRepository[str]()
repository.save("order-1", "created")

assert repository.get("order-1") == "created"
```

## Unit Of Work

```python
from kairos.data import InMemoryUnitOfWork


unit_of_work = InMemoryUnitOfWork()
unit_of_work.on_commit(lambda: print("committed"))
unit_of_work.commit()
```

## Migrations

```python
from kairos.data import Migration, apply_migrations


plan = apply_migrations(
    (
        Migration("001-create-orders", up=lambda: None),
        Migration("002-add-status", up=lambda: None),
    ),
    already_applied=("001-create-orders",),
)

assert plan.applied == ("002-add-status",)
```

## Adapter Descriptors

```python
from kairos.data import PostgresAdapter, RedisAdapter


postgres = PostgresAdapter("postgresql://localhost/orders")
redis = RedisAdapter("redis://localhost:6379/0")
```

## Public API

- `Repository`
- `InMemoryRepository`
- `repository_from_key`
- `InMemoryUnitOfWork`
- `Migration`
- `MigrationPlan`
- `apply_migrations`
- `SqlAlchemyAdapter`
- `PostgresAdapter`
- `MySQLAdapter`
- `MongoDBAdapter`
- `RedisAdapter`
