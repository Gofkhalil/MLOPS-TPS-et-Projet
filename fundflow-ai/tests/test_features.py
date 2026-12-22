import pandas as pd
import pytest

from fundflow.data.features import build_exact_horizon_labels, build_features


def sample():
    return pd.DataFrame({"date":pd.to_datetime(["2024-01-01","2024-01-08","2024-01-16"]),"category":["Actions"]*3,"net_assets_mad":[100,110,120],"subscriptions_mad":[10,20,30],"redemptions_mad":[5,8,10],"fund_count":[2,2,3]})


def test_exact_horizon_does_not_interpolate_missing_week():
    f=build_features(sample()); out=build_exact_horizon_labels(f)
    assert out.loc[0,"future_net_flow_mad"] == 12
    assert pd.isna(out.loc[1,"future_net_flow_mad"])


def test_features_use_prior_observations_only():
    f=build_features(sample())
    assert pd.isna(f.loc[0,"net_flow_ratio_lag_1"])
    assert f.loc[1,"net_flow_ratio_lag_1"] == 5.0


def test_target_name_is_rejected_as_feature():
    from fundflow.data.features import assert_causal_features
    with pytest.raises(ValueError): assert_causal_features(["label_net_flow_ratio_pct"])
