from benchmarks.performance_gates import assert_performance_gates


def test_performance_gates_stay_above_regression_thresholds() -> None:
    results = assert_performance_gates()

    assert all(result.passed for result in results)
