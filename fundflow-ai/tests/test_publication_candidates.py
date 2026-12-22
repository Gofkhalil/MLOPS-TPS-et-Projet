import pandas as pd

from fundflow.ml.publication_candidates import metrics, previous_forecast, save_json, split_publications


def publications(dates):
    frame = pd.DataFrame({"date": pd.to_datetime(dates)})
    frame["target_date"] = frame.date + pd.DateOffset(days=7)
    return frame


def test_compare_before_refit_and_purge_boundary():
    history = publications(["2025-12-12"])
    fresh = publications(["2026-11-20", "2026-11-27", "2026-12-04", "2026-12-11"])
    train, held_out, full = split_publications(history, fresh, 2)
    assert train.target_date.max() < held_out.date.min()
    assert len(train) == 2 and len(held_out) == 2 and len(full) == 5


def test_previous_refit_can_only_score_unseen_targets(tmp_path):
    previous = tmp_path / "candidates" / "old"
    previous.mkdir(parents=True)
    save_json(tmp_path / "latest.json", {"fingerprint": "old", "decision": "insufficient_evidence"})
    save_json(previous / "comparison.json", {"validation_target_to": "2026-11-27"})
    dates = publications(["2026-11-20", "2026-11-27"])
    selected, unseen = previous_forecast(tmp_path, "new", dates)
    assert selected == previous and unseen.date.tolist() == [pd.Timestamp("2026-11-27")]
    assert previous_forecast(tmp_path, "old", dates)[0] is None


def test_auc_undefined_when_publication_has_one_class():
    y = pd.Series([1, 1])
    assert metrics("classification", y, pd.Series([0.5, 0.9]))["roc_auc"] is None
