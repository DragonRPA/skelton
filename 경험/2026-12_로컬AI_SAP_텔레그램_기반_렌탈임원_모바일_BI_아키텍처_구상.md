# 🔬 [경험] 로컬 설치형 AI + SAP + 텔레그램 기반 IT·OA 렌탈 임원 전용 모바일 BI 시스템 v2.0 구축 완료

- **기록일시**: 2026-12-14 01:08
- **카테고리**: 🔬 경험 (`skelton/경험`)
- **관련 프로젝트**: `AJN` (`d:/01.AntiGravity/AJN`)
- **사이클 연결 링크**:
  - 💡 발상: [2026-12_로컬AI_SAP_텔레그램_기반_렌탈임원_모바일_BI_아키텍처_구상.md](../발상/2026-12_로컬AI_SAP_텔레그램_기반_렌탈임원_모바일_BI_아키텍처_구상.md)
  - 📋 계획: [2026-12_로컬AI_SAP_텔레그램_기반_렌탈임원_모바일_BI_아키텍처_구상.md](../계획/2026-12_로컬AI_SAP_텔레그램_기반_렌탈임원_모바일_BI_아키텍처_구상.md)

---

## 1. 구축 완결 성과 요약

1. **선언형 무코드 양식·필드 변경 아키텍처 (`config/schema_registry.json` + `config/kpi_registry.json`) 완결**:
   - 상단 결재란(1~4행)으로 헤더가 5행으로 밀린 부하직원 엑셀, 부서 병합셀, 중간 소계·합계 행, 미매핑 신규 컬럼(`창고위치비고`)을 코드 하드코딩 0줄로 자동 감지·정제하고, 내근 웹 UI에서 1클릭으로 미매핑 컬럼을 정규 SQLite 테이블 컬럼(`ALTER TABLE`) 및 바인딩으로 승격하는 동적 데이터 계약을 검증 완료했다.
2. **외장 GPU 없는 일반 업무용 PC(Zero-GPU) 초경량·무결성 BI 엔진**:
   - Python 표준 `sqlite3` 분석 뷰 5종(`v_capex_defense`, `v_contract_profitability`, `v_reconciliation_audit`, `v_org_performance`, `v_red_flags`)으로 자본 가동률·구매 품의 CAPEX 방어·부하직원 보고서↔SAP 원장 불일치 적발을 0.05초 내 1원 오차 없이 계산하고, 로컬 Ollama(`exaone3.5:2.4b`) 선택 연동 시에만 권고 코멘트를 보강하도록 분리했다.
3. **WebCrypto 호환 `AES-256-GCM` 오프라인 단일 HTML & `AES-256` 암호화 PDF 경량화**:
   - Python `cryptography`(`PBKDF2-HMAC-SHA256` 21만 회 + `AES-256-GCM`)와 브라우저 내장 `window.crypto.subtle`을 1:1 정합시켜 외부 서버 통신 없이 스마트폰에서 암호 복호화 후 탭·필터·고밀도 그리드가 작동하는 62KB 단일 HTML 리포트를 구현했다.

---

## 2. 핵심 기술적 발견 및 해결 기록

- **PyMuPDF 한글 폰트(`malgun.ttf`) 임베딩 시 PDF 용량 16.9MB 폭증 해결 (`doc.subset_fonts()`)**:
  - Windows `malgun.ttf` 전체 폰트를 그대로 저장하면 1페이지 브리핑 PDF가 `16.9MB`로 비대화되어 모바일 메신저 전송에 부적합함을 산출물 크기 실측에서 발견했다.
  - `doc.save()` 직전 `doc.subset_fonts()`와 `garbage=4, deflate=True`를 적용하여 `AES-256` 암호화를 유지하면서도 PDF 크기를 **`16.9MB` ➔ `151KB` (99.1% 경량화)**로 단축했다.
- **PM ➔ 엔지니어 ➔ UI/UX 서브에이전트 3단 검수 체인 가동**:
  - `ui_ux_auditor` 감사를 통해 괄호 부연 설명 잔존, 우측에 치우친 인라인 결재·대사 조치 컬럼, `.panel-box` 내부 `.grid-container` 카드 중첩, 모바일 HTML의 인라인 `JSON.stringify` 따옴표 DOM 깨짐 위험을 사전 적발·교정하여 헌장 카테고리 III **5/5 ALL PASS**를 달성했다.
