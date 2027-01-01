"""Backtest runner over CSV closes: date,close"""
import csv
import math
import random

from .paper import PaperPortfolio
from .risk import RiskLimits, kill_switch, position_size
from .strategy import evaluate


def load_csv(path: str) -> list[tuple[str, float]]:
    with open(path, newline="", encoding="utf-8") as fh:
        return [(row["date"], float(row["close"])) for row in csv.DictReader(fh)]


def synthetic(days: int = 365, seed: int = 7) -> list[tuple[str, float]]:
    rng = random.Random(seed)
    price, rows = 100.0, []
    for day in range(days):
        drift = 0.0015 * math.sin(day / 45.0)
        price *= 1 + drift + rng.gauss(0, 0.015)
        rows.append((f"day-{day + 1:03d}", round(price, 4)))
    return rows


def run(rows: list[tuple[str, float]], limits: RiskLimits | None = None) -> dict:
    limits = limits or RiskLimits()
    pf = PaperPortfolio()
    closes: list[float] = []
    peak = pf.cash
    day_start = pf.cash  # 일봉 기준: 전날 종가 자산이 오늘 시작 자산
    stopped = None
    for when, price in rows:
        closes.append(price)
        equity = pf.equity(price)
        peak = max(peak, equity)
        stopped = kill_switch(equity, peak, day_start, limits)
        if stopped:
            pf.sell_all(price, when)
            break
        if pf.qty > 0 and pf.entry_price and price <= pf.entry_price * (1 - limits.stop_loss_pct):
            pf.sell_all(price, when)
            day_start = pf.equity(price)
            continue
        signal = evaluate(closes)
        if signal.action == "BUY":
            pf.buy(price, position_size(equity, price, limits), when)
        elif signal.action == "SELL":
            pf.sell_all(price, when)
        day_start = pf.equity(price)
    final_price = rows[-1][1] if rows else 0.0
    if pf.qty > 0:
        pf.sell_all(final_price, rows[-1][0])
    final_equity = pf.cash
    return {
        "start_equity": 10_000.0,
        "final_equity": round(final_equity, 2),
        "return_pct": round((final_equity / 10_000.0 - 1) * 100, 2),
        "trades": pf.trades,
        "trade_count": len(pf.trades),
        "stopped": stopped,
        "mode": "paper/backtest only - 실거래 아님",
    }
