#!/usr/bin/env python3
"""AI Trading Bot - paper/backtest mode only.

실거래는 코드에 없다. 거래소 연결은 CEO 승인 + 별도 검수 후에만 추가한다.
"""
import argparse
import json

from bot.backtest import load_csv, run, synthetic


def main() -> None:
    parser = argparse.ArgumentParser(description="AI 트레이딩 봇 (페이퍼/백테스트 전용)")
    parser.add_argument("--csv", help="date,close 형식 CSV 경로. 없으면 합성 데이터 사용")
    parser.add_argument("--days", type=int, default=365)
    args = parser.parse_args()
    rows = load_csv(args.csv) if args.csv else synthetic(args.days)
    print(json.dumps(run(rows), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
