---
name: public-rfp-analyzer
description: >-
  Use this skill whenever the user provides a public or institutional Request for Proposal (RFP / 입찰제안요청서 / 과업지시서 / 입찰공고문)
  for IT system maintenance, operation, or functional enhancement, or asks to compare a new RFP against the standard
  public maintenance baseline, identify matching vs non-matching requirements, check bidding eligibility, prepare submission
  documents, or calculate quantitative evaluation scores and bid cost breakdowns.
---

# 공공기관 유지보수·기능개선 RFP 표준 대조 및 입찰 분석 스킬

본 스킬은 신규 입찰제안요청서(RFP) 또는 입찰공고문이 주어졌을 때, 사내 표준 기준선 문서인 [2026-12_공공기관_표준_유지보수용역_입찰_및_이행_표준가이드.md](../../../계획/2026-12_공공기관_표준_유지보수용역_입찰_및_이행_표준가이드.md) 및 [baseline_rfp_schema.json](./references/baseline_rfp_schema.json)과 1:1 대조하여 **일치 항목(`MATCH`)**, **불일치·변경 항목(`DIFF`)**, **독소·위험 조항(`RISK`)**, **확인 필요 항목(`CHECK`)**을 즉시 식별한다.

## 실행 절차

### 1단계: 기준선 스키마 로드
1. [baseline_rfp_schema.json](./references/baseline_rfp_schema.json)을 읽어 7대 영역 35개 표준 기준 항목(`B-01` ~ `B-35`)을 로드한다.
2. 필요 시 상세 이행 기준 및 제출서류 표준 목록은 [2026-12_공공기관_표준_유지보수용역_입찰_및_이행_표준가이드.md](../../../계획/2026-12_공공기관_표준_유지보수용역_입찰_및_이행_표준가이드.md)를 참조한다.

### 2단계: 신규 RFP 35개 항목 추출 및 4단 판정
사용자가 제공한 신규 RFP(PDF, HWP, 텍스트 등)에서 `B-01` ~ `B-35`에 대응하는 조건을 전수 추출하고 각 항목을 아래 4가지 상태 중 하나로 분류한다:
- `RISK` (독소·위험): 단독 입찰 결격 사유(추가 면허, 특정 솔루션 실적 제한, 공동수급·하도급 불허 하의 타사 패키지 종속), 상주 인력 요구로 인한 원가 급증, 현장 설명회 필수 참석, 과도한 무상 개발 범위, SLA 지체배상금 강화 등 사업성·자격에 직접 타격을 주는 불일치 항목.
- `DIFF` (불일치·변경): 자격 결격은 아니나 기준선과 수치·절차·제출방식이 달라 입찰 준비 시 수정 반영해야 하는 항목(예: 오프라인 책자 제출, 배점 80:20, 매수 제한 50매, 무상중첩 기간 없음, 착수계 10일 이내 등).
- `MATCH` (일치): 표준 기준선과 본질적 요건·기준이 동일한 항목.
- `CHECK` (확인필요): RFP 본문에 생략되어 반드시 **입찰공고문(나라장터)** 또는 **서면질의서**로 확인해야 하는 항목(예: 직접생산확인증명서 세부품명 코드, 공동수급 허용 여부 미기재 등).

### 3단계: 정량점수 및 원가 검증 스크립트 실행 (숫자 검증 시)
예산·실적·원가 계산이 필요한 경우 암산하지 않고 [rfp_bid_calculator.py](./scripts/rfp_bid_calculator.py)를 실행하여 검증한다:

```powershell
# 1) 정량평가 점수 및 협상적격(85%) 통과용 정성 목표점수 역산
python .agents/skills/public-rfp-analyzer/scripts/rfp_bid_calculator.py score --budget-inc-vat 67128900 --max-record-ex-vat 65000000 --count-grade 미 --startup-under-7y --cert-points 3

# 2) 산출내역서(일반관리비 6% 이내, 이윤 10% 이내, 부가세 10%) 원가 정합성 검증
python .agents/skills/public-rfp-analyzer/scripts/rfp_bid_calculator.py cost --dev-cost 15000000 --maint-cost 38000000 --admin-rate 0.06 --profit-rate 0.08 --truncate-thousand --budget 67128900

# 3) JSON 추출 파일 기반 35개 항목 표준 마크다운 비교표 렌더링
python .agents/skills/public-rfp-analyzer/scripts/rfp_bid_calculator.py diff --input <추출_결과.json>
```

### 4단계: 사용자 보고 표준 출력 포맷
비교 결과는 항상 아래 순서로 간결하고 건조하게 보고한다:

1. **종합 판정 (Go / Conditional Go / No-Go)** 및 3대 핵심 요약(예산·기간, 입찰자격 특이점, 수익성 리스크).
2. **불일치(`DIFF`) 및 위험·독소(`RISK`) 항목 집중 대조표** — 기준선 대비 달라진 점과 실무 대응 조치를 최상단에 배치.
3. **공고문·서면질의 필수 확인 항목(`CHECK`)**.
4. **표준 기준선 일치 항목(`MATCH`) 요약표**.
5. **당해 입찰 맞춤 제출서류 가감 목록** (표준 4대 패키지 대비 추가·제외 서류 명시).
