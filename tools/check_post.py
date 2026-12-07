"""AI 매장비서 클과장 — 게시글 최소 점검 (표준 라이브러리만 사용)

사용법:
    python tools/check_post.py 작업/<이름>/결과물.md

하는 일 (AI가 어림하던 것을 코드가 센다):
  1. '## 본문' 에서 근거 번호 (#n) 를 뺀 글자 수(공백 포함) — 기준 6번 (300~600자)
  2. '## 해시태그' 개수 — 기준 7번 (5개 이하)
  3. 제목·본문·해시태그 안의 금지어 — 기준 4번 (설명 섹션은 보지 않는다)
  4. 근거 번호를 뺀 '게시용 사본'을 같은 폴더의 게시용.md 로 저장 — 점주가 그대로 복사해 게시
결과는 화면에 출력한다. 판정은 reviewer가 한다(이 도구는 숫자만 잰다).
"""
import pathlib
import re
import sys

BANNED = ["보장", "확실", "100%", "무조건", "최고", "대박", "후회"]
REF = re.compile(r"\s*\(#\d+(?:\s*[,·~\-]\s*#?\d+)*\)")


def section(text, name):
    m = re.search(r"^## " + name + r"\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1).strip() if m else ""


def main(path):
    p = pathlib.Path(path)
    t = p.read_text(encoding="utf-8")
    title, body, tags = section(t, "제목"), section(t, "본문"), section(t, "해시태그")
    clean_title, clean_body = REF.sub("", title).strip(), REF.sub("", body).strip()
    n_chars = len(clean_body)
    n_tags = len(re.findall(r"#[^\s#()]+", tags))
    hits = [w for w in BANNED if w in clean_title + clean_body + tags]

    print(f"점검 대상: {p}")
    print(f"- 기준6 본문 글자 수(근거 번호 제외, 공백 포함): {n_chars}자 -> {'예' if 300 <= n_chars <= 600 else '아니오'}")
    print(f"- 기준7 해시태그: {n_tags}개 -> {'예' if n_tags <= 5 else '아니오'}")
    print(f"- 기준4 금지어(제목·본문·해시태그): {hits if hits else '없음'} -> {'아니오' if hits else '예'}")

    out = p.with_name("게시용.md")
    out.write_text(f"{clean_title}\n\n{clean_body}\n\n{tags}\n", encoding="utf-8")
    print(f"- 게시용 사본: {out} (점주가 읽고 고친 뒤 직접 게시)")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("사용법: python tools/check_post.py <결과물.md>")
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1])
