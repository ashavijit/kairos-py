from kairos.data import (
    InMemoryRepository,
    InMemoryUnitOfWork,
    Migration,
    PostgresAdapter,
    apply_migrations,
    repository_from_key,
)


def test_in_memory_repository_saves_lists_and_deletes_entities() -> None:
    repository = InMemoryRepository[str]()

    repository.save("1", "alpha")
    repository.save("2", "beta")

    assert repository.get("1") == "alpha"
    assert repository.list() == ("alpha", "beta")

    repository.delete("1")

    assert repository.get("1") is None


def test_repository_from_key_builds_repository() -> None:
    repository = repository_from_key(("alpha", "beta"), lambda item: item[:1])

    assert repository.get("a") == "alpha"


def test_unit_of_work_runs_callbacks() -> None:
    events: list[str] = []
    unit_of_work = InMemoryUnitOfWork()
    unit_of_work.on_commit(lambda: events.append("commit"))
    unit_of_work.on_rollback(lambda: events.append("rollback"))

    unit_of_work.commit()
    unit_of_work.rollback()

    assert unit_of_work.committed
    assert unit_of_work.rolled_back
    assert events == ["commit", "rollback"]


def test_apply_migrations_skips_existing_migrations() -> None:
    events: list[str] = []
    migrations = (
        Migration(id="001", up=lambda: events.append("001")),
        Migration(id="002", up=lambda: events.append("002")),
    )

    plan = apply_migrations(migrations, already_applied=("001",))

    assert plan.applied == ("002",)
    assert plan.skipped == ("001",)
    assert events == ["002"]


def test_adapter_descriptors_expose_names() -> None:
    assert PostgresAdapter("postgres://localhost/app").name == "postgres"
