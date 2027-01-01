# AI 트레이딩 봇 (오픈소스 도구 기반)

뮤즈·피클·GitHub·클로드·Aside·ChatGPT·메타AI·n8n 역할 분담으로 운영하되,
**실제 매매 신호는 결정적 코드(SMA+RSI+리스크 한도)만** 냅니다.
AI는 조사·검수·보고만 하고, 주문 권한은 없습니다.

## 현재 상태 (2027-01-01 구축)

- 모드: **페이퍼 트레이딩 / 백테스트 전용**. 실거래 코드 없음.
- 수익 보장 없음. 합성 데이터 백테스트 결과는 실제 수익이 아닙니다.
- 거래소 API 키는 채팅에 넣지 않습니다. 필요해지면 보안 입력란으로만 받습니다.
- GitHub 푸시, n8n 배포, 실거래 전환은 CEO 승인 후에만 합니다.

## 실행

```bash
cd ~/workspace/ai-trading-bot
python3 main.py                 # 합성 데이터 365일 백테스트
python3 main.py --csv data/sample.csv
python3 -m unittest discover -s tests -v
```

## 구성

| 파일 | 역할 |
|---|---|
| `bot/strategy.py` | SMA 10/30 추세 + RSI 필터 신호 |
| `bot/risk.py` | 종목 20% 상한, 일일 -2% 중단, 낙폭 -10% 킬스위치, -5% 손절 |
| `bot/paper.py` | 가상 포트폴리오 (수수료 0.1% 가정) |
| `bot/backtest.py` | CSV/합성 데이터 백테스트 |
| `n8n/workflow.json` | n8n 스케줄→신호 확인→알림 워크플로 (가져오기용) |
| `docker-compose.yml` | n8n 셀프호스팅 |
| `.github/workflows/ci.yml` | GitHub Actions 자동 테스트 |
| `docs/AGENTS.md` | AI 8개 역할·연결 상태·금지 규칙 |

## n8n 연결

```bash
docker compose up -d   # http://localhost:5678
```
n8n 화면에서 `n8n/workflow.json`을 Import한 뒤, 알림 채널(텔레그램/이메일)
자격증명은 n8n 보안 저장소에 직접 입력합니다. 이 저장소에는 비밀값이 없습니다.
참고: n8n은 소스 공개(fair-code) 도구이며 OSI 오픈소스는 아닙니다.

## 실거래 전환 조건 (전부 충족 전 금지)

1. 실제 시장 데이터 백테스트 + 최소 30일 페이퍼 운용 기록
2. 거래소 API 키는 출금 권한 없이, 보안 입력란으로만 등록
3. CEO 최종 승인
4. 소액 한도부터 시작, 킬스위치 유지
