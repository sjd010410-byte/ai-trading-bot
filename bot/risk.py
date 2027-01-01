"""Hard risk limits. No AI agent can override these at runtime."""
from dataclasses import dataclass


@dataclass
class RiskLimits:
    max_position_pct: float = 0.20      # 한 종목 최대 20%
    max_daily_loss_pct: float = 0.02    # 하루 -2%면 중단
    max_drawdown_pct: float = 0.10      # 고점 대비 -10%면 킬스위치
    stop_loss_pct: float = 0.05         # 진입가 대비 -5% 손절
    live_trading: bool = False          # CEO 승인 전 실거래 금지


def position_size(equity: float, price: float, limits: RiskLimits) -> float:
    if equity <= 0 or price <= 0:
        return 0.0
    return (equity * limits.max_position_pct) / price


def kill_switch(equity: float, peak_equity: float, day_start_equity: float,
                limits: RiskLimits) -> str | None:
    if peak_equity > 0 and equity <= peak_equity * (1 - limits.max_drawdown_pct):
        return "최대 낙폭 도달: 킬스위치"
    if day_start_equity > 0 and equity <= day_start_equity * (1 - limits.max_daily_loss_pct):
        return "일일 손실 한도 도달: 중단"
    return None
