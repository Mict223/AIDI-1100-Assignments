"""Prediction-time features shared by A4 training and the A5 handoff."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Mapping

import numpy as np

BASE_FEATURES = ["zipcode", "bldgclass", "lotarea", "bldgarea", "numfloors", "age"]
FEATURES = BASE_FEATURES + ["yearbuilt_unknown", "numfloors_missing"]
CATEGORICAL_FEATURES = ["zipcode", "bldgclass"]
AREA_FEATURES = ["lotarea", "bldgarea"]
NUMERIC_FEATURES = ["lotarea", "bldgarea", "numfloors", "age", "yearbuilt_unknown", "numfloors_missing"]


def _number(value: Any) -> float:
    try:
        if value is None or str(value).strip() in {"", "NA", "N/A", "null", "None"}:
            return float("nan")
        number = float(value)
        return number if np.isfinite(number) else float("nan")
    except (TypeError, ValueError):
        return float("nan")


def build_features(lot: Mapping[str, Any], sale_date: date | datetime | str) -> dict[str, Any]:
    """Build approved A3 predictors from one matched PLUTO row and proposed date."""
    if isinstance(sale_date, str):
        sale_date = date.fromisoformat(sale_date[:10])
    yearbuilt = _number(lot.get("yearbuilt"))
    yearbuilt_unknown = int(not np.isfinite(yearbuilt) or yearbuilt == 0)
    floors = _number(lot.get("numfloors"))
    zipcode = str(lot.get("zipcode", "")).strip()
    building_class = str(lot.get("bldgclass", "")).strip()
    return {
        "zipcode": zipcode if zipcode.lower() not in {"", "nan", "none"} else np.nan,
        "bldgclass": building_class if building_class.lower() not in {"", "nan", "none"} else np.nan,
        "lotarea": _number(lot.get("lotarea")),
        "bldgarea": _number(lot.get("bldgarea")),
        "numfloors": floors,
        "age": float("nan") if yearbuilt_unknown else max(0.0, float(sale_date.year - yearbuilt)),
        "yearbuilt_unknown": yearbuilt_unknown,
        "numfloors_missing": int(not np.isfinite(floors)),
    }


def build_features_frame(pluto_rows, sale_dates):
    """Vectorize build_features while keeping a stable feature order."""
    import pandas as pd

    records = [build_features(row, dt) for row, dt in zip(pluto_rows, sale_dates)]
    return pd.DataFrame(records, columns=FEATURES)
