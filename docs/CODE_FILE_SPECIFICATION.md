# 코드 및 자동화 스킬 파일 기능 명세서 (SSOT)

- **최종 동기화 일시**: 2026-12-14
- **대상 저장소**: `d:/01.AntiGravity/000.skelton`

---

## 1. 파일별 역할 및 의존성 명세

| 파일 경로 | 구분 | 핵심 책임 및 기능 | 참조 데이터 / 피참조(`importedBy`) |
| :--- | :--- | :--- | :--- |
| `.agents/skills/public-rfp-analyzer/SKILL.md` | 에이전트 스킬 | 신규 공공 유지보수·기능개선 RFP 입력 시 35개 기준선 대조 및 입찰 적격성·원가 분석 절차 정의 | `references/baseline_rfp_schema.json`, `scripts/rfp_bid_calculator.py`, `계획/2026-12_공공기관_표준_유지보수용역_입찰_및_이행_표준가이드.md` 참조 |
| `.agents/skills/public-rfp-analyzer/references/baseline_rfp_schema.json` | 기준선 스키마 | 공공기관 정보시스템 기능개선·유지보수 RFP 7대 영역 35개 대조 기준선(`B-01`~`B-35`) 및 원가 한도 상수 정의 | `rfp_bid_calculator.py`, `SKILL.md`에서 참조 |
| `.agents/skills/public-rfp-analyzer/scripts/rfp_bid_calculator.py` | 계산·대조 CLI | ① 35개 기준선 조회(`baseline`), ② 정량평가 점수 및 협상적격 85% 정성 커트라인 역산(`score`), ③ 산출내역서 일반관리비(6%)·이윤(10%)·부가세(10%) 검증(`cost`), ④ 신규 RFP JSON 대조 리포트 출력(`diff`) | Python 표준 라이브러리 단독 구동(외부 의존성 없음) |
