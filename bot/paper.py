"""Paper-trading portfolio. Never touches a real exchange."""
from dataclasses import dataclass, field


@dataclass
class PaperPortfolio:
    cash: float = 10_000.0
    qty: float = 0.0
    entry_price: float | None = None
    trades: list[dict] = field(default_factory=list)
    fee_pct: float = 0.001  # 수수료 0.1% 가정

    def equity(self, price: float) -> float:
        return self.cash + self.qty * price

    def buy(self, price: float, qty: float, when: str) -> bool:
        cost = price * qty * (1 + self.fee_pct)
        if qty <= 0 or cost > self.cash or self.qty > 0:
            return False
        self.cash -= cost
        self.qty = qty
        self.entry_price = price
        self.trades.append({"time": when, "side": "BUY", "price": price, "qty": qty})
        return True

    def sell_all(self, price: float, when: str) -> bool:
        if self.qty <= 0:
            return False
        proceeds = price * self.qty * (1 - self.fee_pct)
        pnl = proceeds - (self.entry_price or price) * self.qty
        self.cash += proceeds
        self.trades.append({"time": when, "side": "SELL", "price": price,
                            "qty": self.qty, "pnl": round(pnl, 2)})
        self.qty = 0.0
        self.entry_price = None
        return True
