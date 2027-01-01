"""Open-source rule-based strategy: SMA trend + RSI filter.

AI agents may propose parameter changes, but this deterministic module
is the only thing allowed to emit a trade signal.
"""
from dataclasses import dataclass


@dataclass
class Signal:
    action: str  # BUY | SELL | HOLD
    reason: str
    fast_sma: float | None
    slow_sma: float | None
    rsi: float | None


def sma(values: list[float], period: int) -> float | None:
    if period <= 0 or len(values) < period:
        return None
    return sum(values[-period:]) / period


def rsi(values: list[float], period: int = 14) -> float | None:
    if len(values) <= period:
        return None
    gains, losses = [], []
    for prev, cur in zip(values[-period - 1:-1], values[-period:]):
        diff = cur - prev
        gains.append(max(diff, 0.0))
        losses.append(max(-diff, 0.0))
    avg_gain = sum(gains) / period
    avg_loss = sum(losses) / period
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return 100.0 - (100.0 / (1.0 + rs))


def evaluate(closes: list[float], fast: int = 10, slow: int = 30) -> Signal:
    f, s, r = sma(closes, fast), sma(closes, slow), rsi(closes)
    if f is None or s is None or r is None:
        return Signal("HOLD", "데이터 부족", f, s, r)
    if f > s and r < 70:
        return Signal("BUY", f"상승추세 fast={f:.2f}>slow={s:.2f}, RSI={r:.1f}", f, s, r)
    if f < s or r > 80:
        return Signal("SELL", f"하락추세/과열 fast={f:.2f}, slow={s:.2f}, RSI={r:.1f}", f, s, r)
    return Signal("HOLD", f"조건 미충족 RSI={r:.1f}", f, s, r)
