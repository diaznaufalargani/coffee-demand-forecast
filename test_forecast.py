import unittest

from forecast import backtest, bean_plan, clean, demo


class ForecastTests(unittest.TestCase):
    def setUp(self):
        self.raw = demo()
        self.daily, self.report = clean(self.raw)
        self.monthly = self.daily["cup_terjual"].resample("MS").sum()

    def test_cleaning_finds_every_planted_error(self):
        self.assertEqual(self.report, {"repeated_rows": 7, "typing_errors": 3, "values_filled": 6})
        self.assertFalse(self.daily["cup_terjual"].isna().any())

    def test_promotions_are_not_treated_as_errors(self):
        promo = self.raw.drop_duplicates().set_index("tanggal")
        kept = promo.index[(promo.promo == 1) & promo.cup_terjual.lt(400)]
        self.assertTrue((self.daily.loc[kept, "cup_terjual"] == promo.loc[kept, "cup_terjual"]).all())

    def test_backtest_never_sees_the_final_year(self):
        changed = self.monthly.copy()
        changed.iloc[-12:] *= 2
        self.assertTrue(backtest(self.monthly)[0].equals(backtest(changed)[0]))

    def test_order_scales_with_grams(self):
        _, scores = backtest(self.monthly)
        small, large = bean_plan(self.monthly, scores, 18), bean_plan(self.monthly, scores, 20)
        self.assertAlmostEqual(large.beans_kg.sum() / small.beans_kg.sum(), 20 / 18, places=3)


if __name__ == "__main__":
    unittest.main()
