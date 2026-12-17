from market import Simulation, fair_value


def demo():
    sim = Simulation()
    book = {"yes": [(48, 3), (52, 1)], "no": [(40, 2)]}
    value = fair_value(0.56)
    sim.update(book, value, age=0)
    print("Initial quotes (cents)", sim.orders)
    sim.fill("buy")
    sim.update(book, value, age=1)
    print("After buying one", sim.orders)
    print(f"Cash {sim.cash}c | fees {sim.fees}c | marked P&L {sim.pnl(value):.0f}c")
    print(f"Simulated settlement P&L {sim.settle(425, 425)}c")


if __name__ == "__main__":
    demo()
