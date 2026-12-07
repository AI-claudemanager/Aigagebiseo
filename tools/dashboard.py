"""AI 매장비서 클과장 — log.md 로 대시보드.html 을 만든다 (표준 라이브러리만 사용)

사용법:
    python tools/dashboard.py            # log.md → 대시보드.html

숫자는 log.md 에서만 나온다(CLAUDE.md 총괄 규칙 6). 이 파일에 숫자를 손으로 쓰지 않는다.
지표 3개:
  1. 첫 회 통과율 — 반려 없이 '통과'한 건 ÷ 전체 건 (총괄이 뒤집은 '오판정'은 통과로 세지 않는다)
  2. 근거표 밖 사실 — reviewer가 찾은 건수 합계 (목표 0)
  3. 사람에게 넘긴 것 — '사람에게' 판정 건수와 점주 질문 수 합계
"""
import html
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent


def read_log():
    rows = []
    for line in (ROOT / "log.md").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 8 or not re.match(r"\d{4}-\d{2}-\d{2}", cells[0]):
            continue
        rows.append(dict(날짜=cells[0], 실행=cells[1], 작업=cells[2], 팀=cells[3], 판정=cells[4],
                         반려=int(cells[5] or 0), 밖=int(cells[6] or 0), 사람=cells[7],
                         메모=cells[8] if len(cells) > 8 else ""))
    return rows


def main():
    rows = read_log()
    n = len(rows)
    wrong = [r for r in rows if "오판정" in r["메모"]]
    first_pass = [r for r in rows if r["판정"] == "통과" and r["반려"] == 0 and r not in wrong]
    outside = sum(r["밖"] for r in rows)
    to_human = [r for r in rows if r["판정"] == "사람에게"]
    questions = sum(int(m.group(1)) for r in rows for m in [re.search(r"질문\s*(\d+)", r["사람"])] if m)
    rate = round(100 * len(first_pass) / n) if n else 0

    badge = {"통과": ("ok", "✓ 통과"), "반려": ("warn", "↺ 반려"), "사람에게": ("human", "? 사람에게")}
    trs = []
    for r in rows:
        cls, label = badge.get(r["판정"], ("", r["판정"]))
        memo = html.escape(re.sub(r"\*\*", "", r["메모"]))
        flag = ' class="flag"' if r in wrong else ""
        trs.append(f'<tr{flag}><td>{html.escape(r["실행"])}</td><td>{html.escape(r["작업"])}</td><td>{html.escape(r["팀"])}</td>'
                   f'<td><span class="b {cls}">{label}</span></td><td class="n">{r["반려"]}</td><td class="n">{r["밖"]}</td>'
                   f'<td>{html.escape(r["사람"])}</td><td>{memo}</td></tr>')

    page = f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><title>클과장 대시보드</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root {{ --navy:#0B1530; --blue:#286EF0; --orange:#E07A1F; --ink:#1A1F2E; --sub:#4C5064; --mute:#8A8F9C; --line:#D9DEE8; --bg:#F0F5FA; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; font-family:Pretendard, 'Noto Sans KR', 'Malgun Gothic', sans-serif; color:var(--ink); background:#fff; }}
header {{ background:var(--navy); color:#fff; padding:28px 40px; }}
header h1 {{ margin:0; font-size:24px; }} header p {{ margin:6px 0 0; color:#C9D3E8; font-size:14px; }}
main {{ max-width:1100px; margin:0 auto; padding:28px 40px 48px; }}
.tiles {{ display:grid; grid-template-columns:repeat(3,1fr); gap:16px; }}
.tile {{ background:var(--bg); border-radius:12px; padding:20px 22px; }}
.tile h2 {{ margin:0; font-size:14px; color:var(--sub); font-weight:600; }}
.tile .v {{ font-size:44px; font-weight:800; color:var(--navy); margin:8px 0 4px; font-variant-numeric:tabular-nums; }}
.tile .v small {{ font-size:18px; color:var(--sub); font-weight:600; }}
.tile p {{ margin:0; font-size:13px; color:var(--sub); line-height:1.5; }}
h3 {{ margin:32px 0 10px; font-size:16px; color:var(--blue); }}
table {{ width:100%; border-collapse:collapse; font-size:13px; }}
th {{ background:var(--blue); color:#fff; text-align:left; padding:8px 10px; font-weight:600; }}
td {{ border-bottom:1px solid var(--line); padding:8px 10px; vertical-align:top; color:var(--ink); }}
td.n {{ text-align:right; font-variant-numeric:tabular-nums; }}
tr.flag td {{ background:#FFF4E5; }}
.b {{ display:inline-block; padding:2px 8px; border-radius:10px; font-weight:700; font-size:12px; color:#fff; white-space:nowrap; }}
.b.ok {{ background:var(--blue); }} .b.warn {{ background:var(--orange); }} .b.human {{ background:#C0392B; }}
.note {{ margin-top:14px; font-size:12px; color:var(--mute); line-height:1.6; }}
@media (max-width:760px) {{ .tiles {{ grid-template-columns:1fr; }} main, header {{ padding-left:18px; padding-right:18px; }} }}
</style></head><body>
<header><h1>AI 매장비서 클과장 — 에이전트 운영 대시보드</h1>
<p>가상 기업 · 숫자는 log.md 에서만 계산 (tools/dashboard.py) · 전체 {n}건</p></header>
<main>
<section class="tiles">
  <div class="tile"><h2>① 첫 회 통과율</h2><div class="v">{rate}<small>%</small></div>
  <p>반려 없이 통과 {len(first_pass)}건 / 전체 {n}건.<br>총괄이 뒤집은 오판정 {len(wrong)}건은 통과로 세지 않음.</p></div>
  <div class="tile"><h2>② 근거표 밖 사실</h2><div class="v">{outside}<small>건</small></div>
  <p>reviewer가 찾은 '자료에 없는 숫자·날짜·가격'.<br>목표는 언제나 0.</p></div>
  <div class="tile"><h2>③ 사람에게 넘긴 것</h2><div class="v">{len(to_human)}<small>건</small> · {questions}<small>문항</small></div>
  <p>'사람에게' 판정 {len(to_human)}건, 점주에게 간 질문 {questions}개.<br>줄이는 게 아니라 정확히 넘기는 게 목표.</p></div>
</section>
<h3>실행 기록 (log.md)</h3>
<table><thead><tr><th>실행</th><th>작업</th><th>팀</th><th>최종 판정</th><th>반려</th><th>근거표 밖</th><th>사람에게 넘긴 것</th><th>총괄 메모</th></tr></thead>
<tbody>{''.join(trs)}</tbody></table>
<p class="note">주황 줄은 reviewer가 통과시켰지만 총괄이 오판정으로 본 건입니다. 판정 색에는 항상 글자(✓ 통과 · ↺ 반려 · ? 사람에게)가 함께 붙습니다.<br>
실행 기록 원본: runs/ 폴더 · 고친 이유: docs/배운것.md · 결정 이유: decisions.md</p>
</main></body></html>
"""
    (ROOT / "대시보드.html").write_text(page, encoding="utf-8")
    print(f"대시보드.html: 전체 {n}건, 첫 회 통과율 {rate}%, 근거표 밖 {outside}건, 사람에게 {len(to_human)}건·질문 {questions}개")


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    main()
