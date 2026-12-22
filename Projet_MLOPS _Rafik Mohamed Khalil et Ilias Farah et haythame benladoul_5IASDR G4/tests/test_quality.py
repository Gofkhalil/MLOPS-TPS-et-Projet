import pandas as pd

from fundflow.data.quality import validate_frame
from fundflow.ml.quality_gate import evaluate_gate


def test_quality_rejects_duplicate_date_category():
    frame=pd.DataFrame({"date":["2024-01-01","2024-01-01"],"category":["Actions","Actions"],"net_assets_mad":[10,11]})
    result=validate_frame(frame)
    assert result["valid"] is False
    assert any("Doublons" in message for message in result["errors"])


def test_quality_rejects_nonpositive_assets():
    frame=pd.DataFrame({"date":["2024-01-01"],"category":["Actions"],"net_assets_mad":[0]})
    assert not validate_frame(frame)["valid"]


def test_model_quality_gate_accepts_and_refuses_candidates():
    good={"results":[{"task":"regression","name":"r","mae":1,"inference_p50_ms":5,"model_size_bytes":100},{"task":"regression_baseline","mae":2},{"task":"classification","name":"c","roc_auc":.7,"inference_p50_ms":5,"model_size_bytes":100},{"task":"exceptional_outflow","name":"risk","f1":.3,"always_positive_f1":.2,"inference_p50_ms":5,"model_size_bytes":100}]}
    assert evaluate_gate(good)["passed"]
    good["results"][0]["mae"]=3
    assert not evaluate_gate(good)["passed"]
