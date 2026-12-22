from __future__ import annotations

import pandas as pd

SOURCE_COLUMNS = {"date", "category", "net_assets_mad", "subscriptions_mad", "redemptions_mad", "fund_count"}
FORBIDDEN_FEATURE_TOKENS = ("label_", "future_", "target_", "t_plus", "net_flow_t7")


def build_features(observations: pd.DataFrame) -> pd.DataFrame:
    """Features causales; les retards sont des publications précédentes, pas des dates supposées hebdomadaires."""
    missing = SOURCE_COLUMNS - set(observations.columns)
    if missing: raise ValueError(f"Colonnes source absentes: {sorted(missing)}")
    df = observations.copy()
    df["date"] = pd.to_datetime(df["date"], errors="raise")
    df = df.sort_values(["category", "date"], kind="stable").reset_index(drop=True)
    for col in ("net_assets_mad", "subscriptions_mad", "redemptions_mad", "fund_count"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["net_flow_mad"] = df.subscriptions_mad - df.redemptions_mad
    df["gross_flow_mad"] = df.subscriptions_mad + df.redemptions_mad
    df["subscription_ratio_pct"] = 100 * df.subscriptions_mad / df.net_assets_mad
    df["redemption_ratio_pct"] = 100 * df.redemptions_mad / df.net_assets_mad
    df["net_flow_ratio_pct"] = 100 * df.net_flow_mad / df.net_assets_mad
    df["assets_per_fund_mad"] = df.net_assets_mad / df.fund_count.where(df.fund_count > 0)
    group = df.groupby("category", sort=False, group_keys=False)
    for lag in (1, 2, 3, 4): df[f"net_flow_ratio_lag_{lag}"] = group.net_flow_ratio_pct.shift(lag)
    for window in (4, 12):
        # Exclude the current publication to keep all rolling values causal.
        df[f"net_flow_mean_{window}"] = group.net_flow_ratio_pct.transform(lambda s: s.shift(1).rolling(window, min_periods=2).mean())
        df[f"net_flow_std_{window}"] = group.net_flow_ratio_pct.transform(lambda s: s.shift(1).rolling(window, min_periods=2).std())
    df["outflow_frequency_12"] = group.net_flow_ratio_pct.transform(lambda s: (s.shift(1).lt(0)).rolling(12, min_periods=2).mean())
    df["history_rows"] = group.cumcount()
    df["month"] = df.date.dt.month
    df["week_of_year"] = df.date.dt.isocalendar().week.astype(int)
    df["missing_source_count"] = df[list(SOURCE_COLUMNS - {"date", "category"})].isna().sum(axis=1)
    return df


def build_exact_horizon_labels(frame: pd.DataFrame, horizon_days: int = 7) -> pd.DataFrame:
    """Lie chaque observation à la publication exacte datée t+horizon; n'interpole jamais."""
    if horizon_days <= 0: raise ValueError("horizon_days doit être strictement positif")
    df = frame.copy()
    df["date"] = pd.to_datetime(df.date, errors="raise")
    source = df[["date", "category", "subscriptions_mad", "redemptions_mad"]].copy()
    source["target_date"] = source.date
    source["future_net_flow_mad"] = source.subscriptions_mad - source.redemptions_mad
    source["date"] = source.date - pd.to_timedelta(horizon_days, unit="D")
    labels = source[["date", "category", "target_date", "future_net_flow_mad"]]
    out = df.merge(labels, on=["date", "category"], how="left", validate="one_to_one")
    out["label_net_flow_ratio_pct"] = 100 * out.future_net_flow_mad / out.net_assets_mad
    out["label_outflow"] = out.future_net_flow_mad.lt(0).astype("Int64").where(out.future_net_flow_mad.notna())
    return out


def assert_causal_features(columns: list[str]) -> None:
    bad = [name for name in columns if any(token in name.lower() for token in FORBIDDEN_FEATURE_TOKENS)]
    if bad: raise ValueError(f"Features futures/interdites: {bad}")
