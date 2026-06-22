from kairos.cache import MemoryCacheStore
from kairos.events import EventBus
from kairos.observability import HealthRegistry, InMemoryMetricSink
from kairos.plugins import ExtensionPoint, ExtensionRegistry


def test_extension_point_baselines_are_instantiable() -> None:
    point = ExtensionPoint("metrics.sink", "MetricSink")
    registry = ExtensionRegistry()
    sink = InMemoryMetricSink()

    registry.register(point, sink)

    assert registry.implementations(point) == (sink,)
    assert isinstance(EventBus(), EventBus)
    assert isinstance(MemoryCacheStore(), MemoryCacheStore)
    assert isinstance(HealthRegistry(), HealthRegistry)
