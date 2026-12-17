"""Offline, single-contract research example. Money is in cents."""
from dataclasses import dataclass
from math import isfinite


def fair_value(probability, discount=1):
    if not 0 <= probability <= 1 or not 0 < discount <= 1:
        raise ValueError("invalid probability or discount")
    return 100 * probability * discount


def settlement(observation_bp, strike_bp):
    if not all(map(isfinite, (observation_bp, strike_bp))):
        raise ValueError("invalid observation")
    return 100 if observation_bp > strike_bp else 0


def best_market_prices(book):
    """Normalize positive-sized YES and NO bids into a YES market."""
    def best(levels):
        if not levels:
            raise ValueError("missing side")
        for price, size in levels:
            if type(price) is not int or not 0 < price < 100 or type(size) is not int or size <= 0:
                raise ValueError("invalid level")
        return max(price for price, _ in levels)

    best_yes_bid = best(book.get("yes"))
    best_no_bid = best(book.get("no"))
    best_yes_ask = 100 - best_no_bid
    if best_yes_bid >= best_yes_ask:
        raise ValueError("locked or crossed")
    return best_yes_bid, best_yes_ask


@dataclass(frozen=True)
class Rules:
    tick: int = 2
    half_width: int = 3
    limit: int = 2
    fee: int = 1

    def __post_init__(self):
        if any(type(x) is not int or x <= 0 for x in (self.tick, self.half_width, self.limit)):
            raise ValueError("positive integer settings required")
        if 100 % self.tick or self.tick >= 50 or type(self.fee) is not int or self.fee < 0:
            raise ValueError("invalid tick or fee")


class Simulation:
    def __init__(self, rules=Rules()):
        self.rules = rules
        self.cash = self.position = self.fees = 0
        self.orders = {}
        self.closed = False

    def update(self, book, value, age):
        """Replace both orders. The synthetic clock advances through calls."""
        self.orders.clear()
        if self.closed or not 0 <= age <= 5:
            return
        bid, ask = best_market_prices(book)
        if not 0 <= value <= 100:
            raise ValueError("invalid value")
        r = self.rules
        center = value - self.position * r.tick
        buy = min(center - r.half_width, ask - 1)
        sell = max(center + r.half_width, bid + 1)
        buy = int(buy // r.tick) * r.tick
        sell = -int(-sell // r.tick) * r.tick
        if buy > 0 and self.position < r.limit:
            self.orders["buy"] = buy
        if sell < 100 and self.position > -r.limit:
            self.orders["sell"] = sell

    def fill(self, side):
        price = self.orders.pop(side)
        sign = 1 if side == "buy" else -1
        self.position += sign
        self.fees += self.rules.fee
        self.cash -= sign * price + self.rules.fee

    def pnl(self, mark):
        if not 0 <= mark <= 100:
            raise ValueError("invalid mark")
        return self.cash + self.position * mark

    def settle(self, observation_bp, strike_bp):
        self.cash = self.pnl(settlement(observation_bp, strike_bp))
        self.position = 0
        self.orders.clear()
        self.closed = True
        return self.cash
