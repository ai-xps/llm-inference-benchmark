from inference_bench.statistics import summarise


def test_empty_sample() -> None:
    summary = summarise([])
    assert summary["n"] == 0
    assert summary["mean"] is None
    assert summary["stdev"] is None


def test_single_value_has_null_stdev() -> None:
    summary = summarise([10.0])
    assert summary["n"] == 1
    assert summary["stdev"] is None
    assert summary["p50"] == 10.0


def test_percentiles_and_iqr() -> None:
    values = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]
    summary = summarise(values)
    assert summary["n"] == 10
    assert summary["min"] == 1.0
    assert summary["max"] == 10.0
    assert summary["p50"] == 5.5
    assert summary["p95"] is not None
    assert summary["p95_exploratory"] is True
    assert summary["stdev"] is not None
    assert summary["iqr"] is not None
