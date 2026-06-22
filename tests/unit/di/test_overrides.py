from kairos.di import Container, override_class, override_factory, override_value


def test_override_helpers_create_provider_definitions() -> None:
    class Service:
        def value(self) -> str:
            return "real"

    class FakeService(Service):
        def value(self) -> str:
            return "fake"

    container = Container()
    container.register(Service)
    container.override(override_class(Service, FakeService))

    assert container.resolve(Service, Service).value() == "fake"

    container.override(override_factory(Service, lambda: FakeService()))
    assert container.resolve(Service, Service).value() == "fake"

    replacement = FakeService()
    container.override(override_value(Service, replacement))
    assert container.resolve(Service, Service) is replacement
