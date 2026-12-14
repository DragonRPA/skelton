#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
공공기관 유지보수·기능개선 RFP 기준선 대조 및 정량점수·원가 검증 유틸리티
"""

import argparse
import json
import math
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).resolve().parent.parent
SCHEMA_PATH = BASE_DIR / "references" / "baseline_rfp_schema.json"


def load_schema() -> dict:
    with SCHEMA_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def cmd_baseline(args: argparse.Namespace) -> None:
    schema = load_schema()
    print(f"# {schema['baseline_name']} (v{schema['schema_version']})")
    print(f"- 기준 문서: {schema['source_document']}\n")
    for row in schema["baseline_items"]:
        if args.category and args.category not in row["category"]:
            continue
        print(f"[{row['id']}] ({row['category']}) {row['item']}")
        print(f"  - 기준값: {row['baseline_value']}")
        print(f"  - 리스크 체크: {row['risk_trigger']}")


def calc_amount_score(max_single_record_ex_vat: float, estimated_price_ex_vat: float) -> tuple[float, float]:
    if max_single_record_ex_vat <= 0 or estimated_price_ex_vat <= 0:
        return 0.0, 0.0
    ratio = (max_single_record_ex_vat / estimated_price_ex_vat) * 100.0
    if ratio >= 100.0:
        score = 5.0
    elif ratio >= 80.0:
        score = 4.5
    elif ratio >= 60.0:
        score = 4.0
    elif ratio >= 40.0:
        score = 3.5
    else:
        score = 3.0
    return round(ratio, 2), score


def cmd_score(args: argparse.Namespace) -> None:
    estimated_ex_vat = args.budget_inc_vat / 1.1
    ratio, amt_score = calc_amount_score(args.max_record_ex_vat, estimated_ex_vat)

    count_grade_map = {"수": 5.0, "우": 4.5, "미": 4.0, "양": 3.5, "가": 3.0, "미제출": 0.0}
    cnt_score = count_grade_map.get(args.count_grade, 0.0)

    if args.startup_under_7y and estimated_ex_vat < 220_000_000:
        credit_score = 6.0
        credit_note = "창업 7년 이내 특례 만점 적용 (고시금액 미만)"
    else:
        credit_map = {"BBB0이상": 6.0, "BB-이상": 5.7, "B-이상": 5.4, "CCC+이하": 4.2}
        credit_score = credit_map.get(args.credit_tier, 4.2)
        credit_note = f"신용평가 등급({args.credit_tier}) 적용"

    if args.cert_points >= 3:
        cert_score = 4.0
    elif args.cert_points == 2:
        cert_score = 3.0
    elif args.cert_points == 1:
        cert_score = 2.0
    else:
        cert_score = 0.0

    quant_total = round(amt_score + cnt_score + credit_score + cert_score, 2)
    tech_max = args.tech_max
    qual_max = tech_max - 20.0
    cutoff = round(tech_max * 0.85, 2)
    needed_qual = max(0.0, round(cutoff - quant_total, 2))
    needed_qual_pct = round((needed_qual / qual_max) * 100.0, 2) if qual_max > 0 else 0.0

    print("## 정량적 평가 시뮬레이션 및 협상적격 커트라인 분석")
    print(f"- 당해 사업 예산(VAT 포함): {args.budget_inc_vat:,.0f}원 / 추정가격(VAT 제외): {estimated_ex_vat:,.0f}원")
    print(f"- [1] 수행실적(금액): {amt_score:.1f} / 5.0점 (단일최대실적 규모비율 {ratio:.2f}%)")
    print(f"- [2] 수행실적(건수): {cnt_score:.1f} / 5.0점 (예상 상대평가 등급: {args.count_grade})")
    print(f"- [3] 경영상태(신용): {credit_score:.1f} / 6.0점 ({credit_note})")
    print(f"- [4] 기술·품질인증 : {cert_score:.1f} / 4.0점 (보유 인증 합계: {args.cert_points}점)")
    print(f"- **정량평가 합계**: **{quant_total:.2f} / 20.00점**")
    print(f"- **협상적격 커트라인(기술 {tech_max:.0f}점의 85%)**: **{cutoff:.2f}점**")
    print(
        f"- **정성평가({qual_max:.0f}점 만점) 최소 필요 점수**: "
        f"**{needed_qual:.2f}점 이상** (득점률 {needed_qual_pct:.1f}% 이상 필요)"
    )


def cmd_cost(args: argparse.Namespace) -> None:
    if not (0.0 <= args.admin_rate <= 0.06):
        raise SystemExit("오류: 일반관리비율은 6%(0.06) 이내여야 합니다.")
    if not (0.0 <= args.profit_rate <= 0.10):
        raise SystemExit("오류: 이윤율은 10%(0.10) 이내여야 합니다.")

    pure_cost = args.dev_cost + args.maint_cost
    general_admin = math.floor(pure_cost * args.admin_rate)
    profit = math.floor((pure_cost + general_admin) * args.profit_rate) if not args.non_profit else 0
    total_supply = pure_cost + general_admin + profit
    vat = math.floor(total_supply * 0.10)
    gross_total = total_supply + vat
    bid_amount = (gross_total // 1000) * 1000 if args.truncate_thousand else gross_total

    print("## 산출내역서 원가 검증 결과")
    print(f"1. 기능개선(재구축) 순원가 : {args.dev_cost:>14,.0f}원")
    print(f"2. 유지보수 순원가         : {args.maint_cost:>14,.0f}원")
    print(f"3. 순용역원가 합계(1+2)    : {pure_cost:>14,.0f}원")
    print(f"4. 일반관리비({args.admin_rate*100:.1f}%)      : {general_admin:>14,.0f}원 (한도 6% 이내)")
    print(f"5. 이윤({args.profit_rate*100:.1f}%)            : {profit:>14,.0f}원 (한도 10% 이내)")
    print(f"6. 총용역원가(공급가액)    : {total_supply:>14,.0f}원")
    print(f"7. 부가가치세(10%)         : {vat:>14,.0f}원")
    print(f"8. 합계                    : {gross_total:>14,.0f}원")
    print(f"9. 최종 제안금액(투찰금액) : {bid_amount:>14,.0f}원")
    if args.budget > 0:
        rate = (bid_amount / args.budget) * 100.0
        diff = args.budget - bid_amount
        status = "적합 (예산 이하)" if diff >= 0 else "부적합 (사업예산 초과 - 무효 위험!)"
        print(f"- 사업예산 대비 투찰률     : {rate:.2f}% (예산 잔액 {diff:,.0f}원) -> {status}")


def cmd_diff(args: argparse.Namespace) -> None:
    schema = load_schema()
    baseline_map = {item["id"]: item for item in schema["baseline_items"]}
    target_path = Path(args.input)
    with target_path.open("r", encoding="utf-8") as f:
        target = json.load(f)

    obs_map = {row["id"]: row for row in target.get("items", [])}
    counts = {"MATCH": 0, "DIFF": 0, "RISK": 0, "CHECK": 0}
    diff_rows = []
    match_rows = []

    for bid, bitem in baseline_map.items():
        obs = obs_map.get(bid, {"status": "CHECK", "target_value": "RFP 내 명시 확인 필요", "note": ""})
        st = obs.get("status", "CHECK").upper()
        if st not in counts:
            st = "CHECK"
        counts[st] += 1
        record = (bid, bitem["category"], bitem["item"], bitem["baseline_value"], obs.get("target_value", ""), st, obs.get("note", ""))
        if st == "MATCH":
            match_rows.append(record)
        else:
            diff_rows.append(record)

    print(f"# 신규 RFP 대조 리포트: {target.get('rfp_title', '대상 사업')}")
    print(
        f"- **비교 요약**: 총 {len(baseline_map)}개 기준 항목 중 "
        f"일치(`MATCH`) **{counts['MATCH']}건** | "
        f"불일치·변경(`DIFF`) **{counts['DIFF']}건** | "
        f"주의·독소(`RISK`) **{counts['RISK']}건** | "
        f"추가확인(`CHECK`) **{counts['CHECK']}건**\n"
    )

    print("## 1. 불일치·위험·확인필요 항목 (우선 검토 대상)")
    if not diff_rows:
        print("- 모든 항목이 표준 기준선과 일치합니다.\n")
    else:
        print("| 코드 | 판정 | 비교 항목 | 표준 기준선(Baseline) | 신규 RFP 내용 | 실무 대응 메모 |")
        print("| :---: | :---: | :--- | :--- | :--- | :--- |")
        for bid, _, item, bval, tval, st, note in diff_rows:
            print(f"| {bid} | **{st}** | {item} | {bval} | {tval} | {note} |")
        print()

    print("## 2. 표준 기준선 일치 항목")
    if not match_rows:
        print("- 일치 항목 없음")
    else:
        print("| 코드 | 영역 | 비교 항목 | 신규 RFP 확인 내용 |")
        print("| :---: | :--- | :--- | :--- |")
        for bid, cat, item, _, tval, _, _ in match_rows:
            print(f"| {bid} | {cat} | {item} | {tval} |")


def main() -> None:
    parser = argparse.ArgumentParser(description="공공 유지보수 RFP 비교 및 입찰 계산기")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_base = sub.add_parser("baseline", help="35개 표준 기준선 조회")
    p_base.add_argument("--category", default="", help="카테고리 필터 문자열")
    p_base.set_defaults(func=cmd_baseline)

    p_score = sub.add_parser("score", help="정량평가 점수 및 정성 커트라인 역산")
    p_score.add_argument("--budget-inc-vat", type=float, required=True, help="당해 사업예산(부가세 포함, 원)")
    p_score.add_argument("--max-record-ex-vat", type=float, default=0.0, help="최근 3년 단일 최대실적(부가세 제외, 원)")
    p_score.add_argument("--count-grade", choices=["수", "우", "미", "양", "가", "미제출"], default="미", help="실적 건수 상대평가 예상 등급")
    p_score.add_argument("--startup-under-7y", action="store_true", help="창업 7년 이내 기업 여부")
    p_score.add_argument("--credit-tier", choices=["BBB0이상", "BB-이상", "B-이상", "CCC+이하"], default="BBB0이상")
    p_score.add_argument("--cert-points", type=int, default=0, help="보유 기술·품질인증 점수 합계(0~3+)")
    p_score.add_argument("--tech-max", type=float, default=90.0, help="기술능력평가 총 배점(기본 90)")
    p_score.set_defaults(func=cmd_score)

    p_cost = sub.add_parser("cost", help="가격제안서·산출내역서 원가 검증")
    p_cost.add_argument("--dev-cost", type=int, default=0, help="기능개선 순용역원가(원)")
    p_cost.add_argument("--maint-cost", type=int, required=True, help="유지보수 순용역원가(원)")
    p_cost.add_argument("--admin-rate", type=float, default=0.06, help="일반관리비율(0.0~0.06)")
    p_cost.add_argument("--profit-rate", type=float, default=0.10, help="이윤율(0.0~0.10)")
    p_cost.add_argument("--non-profit", action="store_true", help="비영리법인 여부(이윤 제외)")
    p_cost.add_argument("--truncate-thousand", action="store_true", help="제안금액 천원 단위 미만 절사")
    p_cost.add_argument("--budget", type=int, default=0, help="사업예산(부가세 포함, 초과 여부 검증용)")
    p_cost.set_defaults(func=cmd_cost)

    p_diff = sub.add_parser("diff", help="신규 RFP JSON 대조 리포트 생성")
    p_diff.add_argument("--input", required=True, help="신규 RFP 분석 결과 JSON 파일 경로")
    p_diff.set_defaults(func=cmd_diff)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
