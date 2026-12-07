"""AI 매장비서 클과장 —다음 주 요일별 매출 예측표 (표준 라이브러리만 사용)

사용법:
    python tools/forecast.py 작업/<이름>/자료/pos_12주.csv > 작업/<이름>/자료/예측표.md

입력 CSV 열: 날짜(YYYY-MM-DD), 요일, 매출(원), 객수
계산 규칙 (AI가 아니라 이 코드가 숫자를 만든다):
  1. 같은 요일 12주 값의 중앙값을 구하고, 중앙값의 1.5배 초과 또는 0.5배 미만이면 '튀는 날'로 표시해 평균에서 뺀다.
  2. 자료 기간 안에 날짜가 없으면 '빠진 날'로 표시한다.
  3. 다음 주 요일별 예측 = 최근 4주 같은 요일(튀는 날·빠진 날 제외)의 평균, 범위 = 그 값들의 낮은 값~높은 값.
  4. 예약·행사·날씨·공휴일은 반영하지 않는다(리포트에 따로 적게 한다).
"""
import csv
import datetime as dt
import statistics
import sys

WEEKDAYS = ["월", "화", "수", "목", "금", "토", "일"]


def won(v):
    return f"{int(round(v)):,}원"


def main(path):
    rows = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            d = dt.date.fromisoformat(r["날짜"].strip())
            rows[d] = {"매출": int(r["매출"]), "객수": int(r["객수"])}
    if not rows:
        sys.exit("자료가 비어 있습니다.")

    start, end = min(rows), max(rows)
    missing = [start + dt.timedelta(days=i) for i in range((end - start).days + 1)
               if start + dt.timedelta(days=i) not in rows]

    by_wd = {i: sorted(d for d in rows if d.weekday() == i) for i in range(7)}
    outliers = {}
    for wd, days in by_wd.items():
        med = statistics.median(rows[d]["매출"] for d in days)
        for d in days:
            v = rows[d]["매출"]
            if v > med * 1.5 or v < med * 0.5:
                outliers[d] = (v, med)

    out = []
    p = out.append
    p("# 예측표 (tools/forecast.py 가 계산 — AI가 고치지 않는다)\n")
    p(f"- 자료 기간: {start} ~ {end} ({(end - start).days + 1}일, 기록 {len(rows)}일)")
    p("- 방법: 최근 4주 같은 요일 평균, 범위는 그 4주의 낮은 값~높은 값. 튀는 날·빠진 날은 제외")
    p("- 반영하지 않은 것: 예약, 행사, 날씨, 공휴일, 메뉴·가격 변경\n")

    p("## 다음 주 요일별 예측\n")
    p("| 번호 | 날짜 | 요일 | 기준값(평균) | 낮은 값 | 높은 값 | 쓴 날 수 |")
    p("|---|---|---|---|---|---|---|")
    next_mon = end + dt.timedelta(days=(7 - end.weekday()))
    tot_lo = tot_hi = tot_avg = 0
    means = {}
    for i in range(7):
        day = next_mon + dt.timedelta(days=i)
        recent = [d for d in by_wd[i] if d not in outliers][-4:]
        vals = [rows[d]["매출"] for d in recent]
        avg, lo, hi = statistics.mean(vals), min(vals), max(vals)
        means[i] = avg
        tot_lo, tot_hi, tot_avg = tot_lo + lo, tot_hi + hi, tot_avg + avg
        p(f"| F{i + 1} | {day} | {WEEKDAYS[i]} | {won(avg)} | {won(lo)} | {won(hi)} | {len(vals)} |")
    p(f"| F8 | 주간 합계 | - | {won(tot_avg)} | {won(tot_lo)} | {won(tot_hi)} | - |\n")

    quiet = min(means, key=means.get)
    busy = max(means, key=means.get)
    p("## 요일 비교\n")
    p(f"- Q1 가장 한산한 요일: {WEEKDAYS[quiet]}요일 (기준값 {won(means[quiet])})")
    p(f"- Q2 가장 바쁜 요일: {WEEKDAYS[busy]}요일 (기준값 {won(means[busy])})")
    p(f"- Q3 차이: {won(means[busy] - means[quiet])} (바쁜 요일 − 한산한 요일)\n")

    p("## 빠진 날\n")
    if missing:
        for d in missing:
            p(f"- M {d} ({WEEKDAYS[d.weekday()]}) — 기록 없음")
    else:
        p("- 없음")
    p("")
    p("## 튀는 날 (평균에서 뺌)\n")
    if outliers:
        for d, (v, med) in sorted(outliers.items()):
            p(f"- O {d} ({WEEKDAYS[d.weekday()]}) — {won(v)}, 같은 요일 중앙값 {won(med)}의 {v / med:.1f}배")
    else:
        p("- 없음")
    print("\n".join(out))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("사용법: python tools/forecast.py <pos_12주.csv>")
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1])
