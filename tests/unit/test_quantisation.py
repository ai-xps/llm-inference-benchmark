import pytest

from inference_bench.errors import ConfigError
from inference_bench.quantisation import quantisation_record, require_cuda_quantisation
from inference_bench.schemas import ModelSpec


def _model(**overrides) -> ModelSpec:
    payload = {
        "model_id": "Qwen/Qwen3-8B",
        "revision": "b968826d9c46dd6066d109eabc6255188de91218",
        "local_path": "models/Qwen3-8B",
        "quant_method": "bitsandbytes",
        "quant_bits": 4,
        "quant_type": "nf4",
        "double_quant": True,
        "compute_dtype": "bfloat16",
    }
    payload.update(overrides)
    return ModelSpec.model_validate(payload)


def test_unquantised_cuda_load_has_no_bnb_config() -> None:
    model = _model(quant_method="none", quant_bits=16, quant_type=None, double_quant=None)
    assert require_cuda_quantisation(model) is None


def test_nf4_config_is_explicit() -> None:
    config = require_cuda_quantisation(_model())
    assert config is not None
    assert config["bnb_4bit_quant_type"] == "nf4"
    assert config["bnb_4bit_use_double_quant"] is True
    assert config["bnb_4bit_compute_dtype"] == "bfloat16"


def test_four_bit_requires_quant_type_and_double_quant() -> None:
    with pytest.raises(ConfigError, match="quant_type"):
        require_cuda_quantisation(_model(quant_type=None))
    with pytest.raises(ConfigError, match="double_quant"):
        require_cuda_quantisation(_model(double_quant=None))


def test_mlx_affine_is_rejected_on_cuda() -> None:
    with pytest.raises(ConfigError, match="bitsandbytes"):
        require_cuda_quantisation(_model(quant_method="mlx-affine", quant_type=None, double_quant=None))


def test_record_keeps_implementation_fields() -> None:
    record = quantisation_record(_model())
    assert record["quant_method"] == "bitsandbytes"
    assert record["quant_type"] == "nf4"
    assert record["double_quant"] is True
