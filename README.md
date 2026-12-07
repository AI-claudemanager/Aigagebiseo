# AI 매장비서 클과장 — AX 기업 설계와 AI 에이전트 팀 (가상 기업)

MBA "AI활용과 업무자동화설계" 5회차 과제. 외식·소매 점주를 위한 AI 서비스 회사를 **가상으로** 설계하고, Claude Code 서브에이전트로 일을 돌려 본 기록이다. 매장·고객·매출 자료는 모두 가상이다.

- 처음 보는 사람은 [`입구.md`](입구.md) 부터.
- 지표 3개: [`대시보드.html`](대시보드.html) (숫자는 [`log.md`](log.md) 에서만 나온다)
- 왜 이렇게 만들었고 무엇을 고쳤나: [`decisions.md`](decisions.md)
- AX 기업 구상 제안서(15쪽): [`제안서/AI매장비서클과장_AX제안서.pptx`](제안서/AI매장비서클과장_AX제안서.pptx)

## 폴더

```
입구.md · 조직도.md · CLAUDE.md          회사 설명, 팀 구조, 공통 규칙
.claude/agents/                          AI 직원 3명 (researcher · writer · reviewer)
.claude/skills/work/SKILL.md             /work 작업/이름 — 한 건을 처리하는 순서
팀/<팀이름>/기준.md · 양식.md            팀마다 다른 '좋은 결과'의 기준과 목차
tools/forecast.py                        POS CSV → 요일별 예측표 (계산은 AI가 아니라 코드)
작업/                                    샘플 요청서와 자료
runs/                                    돌려본 흔적 (처음과 마지막 포함)
docs/배운것.md                           틀렸던 것과 고친 이유
제안서/                                  AX 기업 구상 제안서 (PPT)
```

## 돌려 보기

```
python tools/forecast.py 작업/매출예측_샘플/자료/pos_12주.csv
```
이 폴더에서 Claude Code를 열고 `/work 작업/샘플1`.
