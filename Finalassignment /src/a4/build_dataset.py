"""Build the eligible-sale comparison pool and labelled 2025 table."""

from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from a4.features import build_features

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw"
OUTPUT = ROOT / "data/processed"
SALES_COLUMNS = {
    "BOROUGH": "sale_borough", "BLOCK": "block", "LOT": "lot",
    "BUILDING CLASS CATEGORY": "category", "ZIP CODE": "sale_zip",
    "SALE PRICE": "sale_price", "SALE DATE": "sale_date",
}
PLUTO_COLUMNS = ["borough", "borocode", "block", "lot", "zipcode", "bldgclass", "lotarea", "bldgarea", "numfloors", "yearbuilt"]


def key_number(values: pd.Series) -> pd.Series:
    return pd.to_numeric(values, errors="coerce").astype("Int64").astype("string")


def read_sales(year: int) -> pd.DataFrame:
    path = RAW / f"{year}_queens.xlsx"
    frame = pd.read_excel(path, header=6, engine="openpyxl")
    frame.columns = [re.sub(r"\s+", " ", str(c)).strip().upper() for c in frame.columns]
    frame = frame.rename(columns=SALES_COLUMNS)
    required = list(SALES_COLUMNS.values())
    absent = [c for c in required if c not in frame]
    if absent:
        raise ValueError(f"{path.name}: required columns missing after header row 7: {absent}")
    frame["source_year"] = year
    frame["source_row"] = np.arange(8, len(frame) + 8)
    frame["sale_price"] = pd.to_numeric(frame["sale_price"], errors="coerce")
    frame["sale_date"] = pd.to_datetime(frame["sale_date"], errors="coerce")
    for col in ["sale_borough", "block", "lot"]:
        frame[col] = key_number(frame[col])
    return frame


def prepare_pool(sales: pd.DataFrame, pluto: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    before = len(sales)
    category_ok = sales["category"].astype("string").str.match(r"^\s*0[1-3]\b", na=False)
    price_ok = sales["sale_price"].ge(10_000)
    date_ok = sales["sale_date"].notna()
    key_ok = sales[["sale_borough", "block", "lot"]].notna().all(axis=1)
    eligible = sales.loc[category_ok & price_ok & date_ok & key_ok].copy()
    eligible["sale_block"] = eligible["block"]
    eligible["sale_lot"] = eligible["lot"]
    eligible["_borough_key"] = eligible["sale_borough"]
    eligible["_block_key"] = eligible["block"]
    eligible["_lot_key"] = eligible["lot"]
    eligible = eligible.drop(columns=["block", "lot"])
    p = pluto.copy()
    p["_borough_key"] = key_number(p["borocode"])
    p["_block_key"] = key_number(p["block"])
    p["_lot_key"] = key_number(p["lot"])
    duplicated_key_count = int(p.duplicated(["_borough_key", "_block_key", "_lot_key"], keep=False).sum())
    p = p.drop_duplicates(["_borough_key", "_block_key", "_lot_key"], keep="first")
    joined = eligible.merge(p[PLUTO_COLUMNS + ["_borough_key", "_block_key", "_lot_key"]], on=["_borough_key", "_block_key", "_lot_key"], how="left", validate="many_to_one", indicator=True)
    matched = joined["_merge"].eq("both")
    valid_zip = joined["zipcode"].astype("string").str.fullmatch(r"\d{5}", na=False)
    joined = joined.loc[matched & valid_zip].copy()
    joined["zipcode"] = joined["zipcode"].astype(str)
    joined["sale_id"] = joined["source_year"].astype(str) + ":" + joined["source_row"].astype(str)
    joined = joined.drop(columns=["_merge", "_borough_key", "_block_key", "_lot_key"])
    report = {
        "raw_rows": before,
        "eligible_before_pluto": int(len(eligible)),
        "excluded_category": int((~category_ok).sum()),
        "excluded_price": int((category_ok & ~price_ok).sum()),
        "excluded_missing_date_or_key": int((category_ok & price_ok & ~(date_ok & key_ok)).sum()),
        "unmatched_pluto": int((~matched).sum()),
        "invalid_or_missing_pluto_zip_among_matches": int((matched & ~valid_zip).sum()),
        "pluto_duplicate_keys_rows": duplicated_key_count,
        "eligible_joined_valid_zip": int(len(joined)),
    }
    return joined, report


def prior_year(date_value: pd.Timestamp) -> pd.Timestamp:
    try:
        return date_value.replace(year=date_value.year - 1)
    except ValueError:
        return date_value.replace(year=date_value.year - 1, day=28)


def label_targets(pool: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    comparisons = pool.sort_values(["zipcode", "sale_date", "sale_id"])
    by_zip = {zip_code: group for zip_code, group in comparisons.groupby("zipcode", sort=False)}
    rows = []
    insufficient = 0
    for _, target in pool.loc[pool["source_year"].eq(2025)].iterrows():
        same_zip = by_zip.get(target["zipcode"])
        if same_zip is None:
            insufficient += 1
            continue
        end = target["sale_date"]
        start = prior_year(end)
        prior = same_zip.loc[(same_zip["sale_date"] >= start) & (same_zip["sale_date"] < end)]
        if len(prior) < 20:
            insufficient += 1
            continue
        median = float(prior["sale_price"].median())
        record = target.to_dict()
        record.update(build_features(target, target["sale_date"]))
        record.update({"comparison_count": int(len(prior)), "comparison_median": median, "label": int(target["sale_price"] > median), "window_start": start.date().isoformat(), "window_end_exclusive": end.date().isoformat()})
        rows.append(record)
    labelled = pd.DataFrame(rows)
    split_report = {}
    if not labelled.empty:
        labelled["period"] = np.where(labelled["sale_date"].dt.month.le(6), "H1", "H2")
        for period, group in labelled.groupby("period"):
            split_report[period] = {"rows": int(len(group)), "positive_count": int(group["label"].sum()), "positive_share": round(float(group["label"].mean()), 6)}
    return labelled, {"2025_eligible_joined": int(pool["source_year"].eq(2025).sum()), "2025_labelled": int(len(labelled)), "2025_without_20_prior_comparisons": int(insufficient), "splits": split_report}


def main() -> None:
    sales = pd.concat([read_sales(2024), read_sales(2025)], ignore_index=True)
    pluto = pd.read_csv(RAW / "nyc_pluto_24v2_csv/pluto_24v2.csv", dtype={"borough": "string", "borocode": "string", "block": "string", "lot": "string", "zipcode": "string", "bldgclass": "string"}, low_memory=False)
    pluto.columns = [str(c).strip().lower() for c in pluto.columns]
    missing = [c for c in PLUTO_COLUMNS if c not in pluto]
    if missing:
        raise ValueError(f"PLUTO required columns missing: {missing}")
    pool, counts = prepare_pool(sales, pluto[PLUTO_COLUMNS])
    labelled, labels = label_targets(pool)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    labelled.to_csv(OUTPUT / "labelled_2025.csv", index=False)
    pool.to_csv(OUTPUT / "eligible_comparison_sales.csv", index=False)
    counts["joined_valid_zip_by_source_year"] = {str(year): int(pool["source_year"].eq(year).sum()) for year in [2024, 2025]}
    report = {"inputs": ["data/raw/2024_queens.xlsx", "data/raw/2025_queens.xlsx", "data/raw/nyc_pluto_24v2_csv/pluto_24v2.csv"], "eligibility_and_join": counts, "labels": labels}
    (OUTPUT / "build_report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
