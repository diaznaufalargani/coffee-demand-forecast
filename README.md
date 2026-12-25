# Coffee demand forecast: how many beans should the shop order?

**A Holt-Winters forecast missed 2025 sales by 2.8% on average. I turned it into a monthly bean order for 2026, from 89 kg in February to 126 kg in December.**

[Interactive case study (Indonesian)](https://diaznaufalargani.github.io/#karya-forecast) · [Slide deck (PDF)](https://diaznaufalargani.github.io/berkas/forecast.pdf)

![Beans to order per month in 2026, lowest in February at 89 kg and highest in December at 126 kg](images/bean-order.png)

| | |
| --- | --- |
| **Role** | Individual project: from raw data to the order plan |
| **Tools** | Python (pandas, statsmodels, matplotlib) |
| **Data** | Synthetic daily sales from a university exercise, 2021 to 2025 |
| **Context** | Coursework, fifth semester, Digital Business at Telkom University Surabaya |

## What I found

1. **Holt-Winters is about three times more accurate.** Its average error on 2025 was 2.8%. Using the last three months gave 8.3%, and using the same month of last year gave 8.5%.
2. **The shop needs about 1,270 kg of beans in 2026.** That covers 68,607 forecast cups at 18 grams each, plus a 2.8% reserve.
3. **Weekends with a promotion are the busiest days.** They sell 32% more than a typical day in the same month.

![Actual sales and forecast for each month of 2025](images/backtest.png)

## How I cleaned the data

| Problem | Count | Treatment |
| --- | ---: | --- |
| Repeated rows | 7 | Removed |
| Values 8 to 11 times too high | 5 | Treated as an extra zero and replaced |
| Daily values filled in total | 23 | Interpolated between the days around them |

Promotion days also look unusually high. I kept them, because those sales really happened in the exercise.

## Recommendation

Order beans by month and add staff on weekends with a promotion. Retrain the model if sales move away from the forecast for three months.

## Limits

- I chose the method with the same year that scored it, so 2.8% may be optimistic.
- 18 grams per cup is an assumption. At 20 grams the shop needs about 137 kg more per year, so real portions should be weighed first.

## Run it

```sh
python -m pip install -r requirements.txt
python forecast.py               # demo on five invented years
python -m unittest               # 4 tests
```

To use another file, run `python forecast.py path/to/sales.csv`. It needs the columns `tanggal` (date), `cup_terjual` (cups sold), `promo` and `hari_libur` (0 or 1). The course data is not in this repository.

| File | Content |
| --- | --- |
| [analysis.ipynb](analysis.ipynb) | Full analysis with charts and output |
| [forecast.py](forecast.py) | Cleaning, three forecasts, backtest and order plan |
| [test_forecast.py](test_forecast.py) | Checks the cleaning, the order formula and that the backtest never sees 2025 |

---

Diaz Naufal Argani · [LinkedIn](https://www.linkedin.com/in/diaz-naufal-argani-9aa937455/)
