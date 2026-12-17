import io
import unittest
from contextlib import redirect_stdout

from demo import demo
from market import Rules, Simulation, best_market_prices, fair_value, settlement

BOOK = {"yes": [(32, 1), (40, 2)], "no": [(35, 1)]}


class MarketTests(unittest.TestCase):
    def test_prices(self):
        self.assertEqual(fair_value(.5, .96), 48)
        for p in (-1, 2, float("nan")):
            self.assertRaises(ValueError, fair_value, p)
        self.assertEqual([settlement(x, 400) for x in (399, 400, 401)], [0, 0, 100])

    def test_grid(self):
        for tick in (1, 2, 5, 10, 20, 25):
            sim = Simulation(Rules(tick=tick))
            for i in range(201):
                sim.update(BOOK, fair_value(i / 200), 0)
                for price in sim.orders.values():
                    self.assertTrue(0 < price < 100 and price % tick == 0)
                self.assertLess(sim.orders.get("buy", 0), sim.orders.get("sell", 100))
                self.assertLess(sim.orders.get("buy", 0), 65)
                self.assertGreater(sim.orders.get("sell", 100), 40)
        self.assertRaises(ValueError, Rules, tick=3)

    def test_refresh(self):
        self.assertEqual(best_market_prices(BOOK), (40, 65))
        sim = Simulation()
        for bad in ([], [(50, 0)], [(70, 1)], [(0, 2)], [(35.5, 1)]):
            sim.update(BOOK, 51, 0)
            self.assertRaises(ValueError, sim.update, dict(BOOK, yes=bad), 51, 0)
            self.assertFalse(sim.orders)
        for age in (-1, 6):
            sim.update(BOOK, 51, 0)
            sim.update(BOOK, 51, age)
            self.assertFalse(sim.orders)

    def test_inventory(self):
        for side, sign in (("buy", 1), ("sell", -1)):
            sim = Simulation()
            for _ in range(2):
                sim.update(BOOK, 50, 0)
                sim.fill(side)
                self.assertRaises(KeyError, sim.fill, side)
            sim.update(BOOK, 50, 0)
            self.assertNotIn(side, sim.orders)
            self.assertEqual(sim.position, sign * 2)
            cash = sim.cash
            self.assertEqual(sim.settle(401, 400), cash + sign * 200)
            sim.update(BOOK, 50, 0)
            self.assertEqual((sim.position, sim.orders), (0, {}))

    def test_round_trip(self):
        sim = Simulation()
        sim.update(BOOK, 50, 0)
        self.assertEqual(sim.orders, {"buy": 46, "sell": 54})
        sim.fill("buy")
        self.assertEqual((sim.cash, sim.pnl(50)), (-47, 3))
        sim.fill("sell")
        self.assertEqual((sim.cash, sim.fees, sim.pnl(0)), (6, 2, 6))

    def test_demo(self):
        for _ in range(2):
            with redirect_stdout(io.StringIO()) as out:
                demo()
            self.assertEqual(out.getvalue(), """Initial quotes (cents) {'buy': 52, 'sell': 60}
After buying one {'buy': 50, 'sell': 58}
Cash -53c | fees 1c | marked P&L 3c
Simulated settlement P&L -53c
""")
