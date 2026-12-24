from inference_bench.comparison import compare_runs, memory_metric_label


def _run(**overrides):
    payload = {
        "run_id": "a",
        "backend": "mlx",
        "model_revision": "rev",
        "tokenizer_id": "tok",
        "prompt_sha256": "hash",
        "temperature": 0.0,
        "seed": 0,
        "max_tokens": 128,
        "enable_thinking": False,
        "requested_input_tokens": 2048,
        "concurrency": 1,
        "quant_method": "mlx-affine",
        "quant_bits": 4,
        "quant_group_size": 64,
    }
    payload.update(overrides)
    return payload


def test_direct_when_keys_match() -> None:
    result = compare_runs(_run(), _run(run_id="b"))
    assert result["eligibility"] == "direct"


def test_indicative_when_quant_runtime_differs() -> None:
    result = compare_runs(_run(), _run(run_id="b", backend="transformers", quant_method="bitsandbytes"))
    assert result["eligibility"] == "indicative"
    assert result["memory_comparable"] is False


def test_controlled_cross_runtime_for_unquantised_bf16() -> None:
    left = _run(quant_method="none", quant_bits=16, quant_group_size=None)
    right = _run(run_id="b", backend="transformers", quant_method="none", quant_bits=16, quant_group_size=None)
    result = compare_runs(left, right)
    assert result["eligibility"] == "controlled_cross_runtime"
    assert result["memory_comparable"] is False


def test_ineligible_when_prompt_differs() -> None:
    result = compare_runs(_run(), _run(run_id="b", prompt_sha256="other"))
    assert result["eligibility"] == "ineligible"


def test_memory_labels_are_backend_specific() -> None:
    assert "VRAM" in memory_metric_label("transformers")
    assert "unified memory" in memory_metric_label("mlx")
    assert "ROCm" in memory_metric_label("rocm")
    assert "host RAM" in memory_metric_label("cpu")
