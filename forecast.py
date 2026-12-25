"""Clean daily coffee sales, compare three forecasts, and turn the best one into a bean order.

python forecast.py                 runs on invented demo data
python forecast.py path/to/sales.csv
The CSV needs the columns tanggal (date), cup_terjual (cups sold), promo and hari_libur (0 or 1).
"""
import sys

import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing

GRAMS_PER_CUP = 18


def demo(seed=7):
    """Five invented years with a trend, a season, seven repeated rows, gaps and typing errors."""
    rng = np.random.default_rng(seed)
    days = pd.date_range("2021-01-01", "2025-12-31")
    trend = np.linspace(90, 170, len(days))
    season = 1 + 0.12 * np.sin(2 * np.pi * (days.dayofyear - 80) / 365)
    promo = (rng.random(len(days)) < 0.17).astype(int)
    cups = np.round(trend * season * (1 + 0.18 * promo) * rng.normal(1, 0.06, len(days)))
    data = pd.DataFrame({"tanggal": days, "cup_terjual": cups, "promo": promo, "hari_libur": 0})
    data.loc[[140, 700, 1200], "cup_terjual"] *= 10
    data.loc[[50, 51, 900], "cup_terjual"] = np.nan
    return pd.concat([data, data.iloc[:7]], ignore_index=True)


def nearby(series):
    """Median of the 30 days around each date."""
    return series.rolling(30, center=True, min_periods=1).median()


def clean(data):
    """Drop repeated rows, then replace typing errors and gaps by interpolation."""
    repeated = int(data.duplicated().sum())
    out = data.drop_duplicates().sort_values("tanggal").set_index("tanggal")
    typo = out["cup_terjual"] > 3 * nearby(out["cup_terjual"])
    out["cup_terjual"] = out["cup_terjual"].mask(typo)
    filled = int(out["cup_terjual"].isna().sum())
    out["cup_terjual"] = out["cup_terjual"].interpolate()
    return out, {"repeated_rows": repeated, "typing_errors": int(typo.sum()), "values_filled": filled}


def last_three_months(train):
    return np.repeat(train.tail(3).mean(), 12)


def same_month_last_year(train):
    return train.tail(12).to_numpy()


def holt_winters(train):
    model = ExponentialSmoothing(train, trend="add", seasonal="add", seasonal_periods=12)
    return model.fit().forecast(12).to_numpy()


MODELS = {"Holt-Winters": holt_winters, "Last 3 months": last_three_months,
          "Same month last year": same_month_last_year}


def backtest(monthly):
    """Train on everything except the final 12 months, then score those 12 months."""
    train, test = monthly.iloc[:-12], monthly.iloc[-12:]
    forecasts = pd.DataFrame({name: model(train) for name, model in MODELS.items()}, index=test.index)
    error = forecasts.rsub(test, axis=0).abs()
    scores = pd.DataFrame({"mae_cups": error.mean(), "mape_pct": error.div(test, axis=0).mean() * 100})
    return forecasts, scores.sort_values("mae_cups").round(1)


def bean_plan(monthly, scores, grams=GRAMS_PER_CUP):
    """Forecast the next 12 months and add a reserve equal to the backtest error."""
    best = scores.index[0]
    start = monthly.index[-1] + pd.offsets.MonthBegin(1)
    cups = pd.Series(MODELS[best](monthly), index=pd.date_range(start, periods=12, freq="MS")).round()
    kg = (cups * grams / 1000).round(1)
    return pd.DataFrame({"cups": cups, "beans_kg": kg,
                         "beans_kg_with_reserve": (kg * (1 + scores.loc[best, "mape_pct"] / 100)).round(1)})


if __name__ == "__main__":
    source = pd.read_csv(sys.argv[1], parse_dates=["tanggal"]) if len(sys.argv) > 1 else demo()
    if len(sys.argv) == 1:
        print("Demo data: these numbers are invented and differ from the README.\n")
    daily, report = clean(source)
    monthly = daily["cup_terjual"].resample("MS").sum()
    _, scores = backtest(monthly)
    plan = bean_plan(monthly, scores)
    print(report, "\n")
    print(scores, "\n")
    print(plan, "\n")
    print(f"Total: {plan.cups.sum():,.0f} cups, {plan.beans_kg_with_reserve.sum():,.0f} kg of beans")
