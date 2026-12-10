# Step 2: gate-filter-inbox

## 읽어야 할 파일

- CLAUDE.md, docs/hgf-2026-12-10/{PRD,ARCHITECTURE,ADR,DESIGN-DOC}.md(설계서 「10. 상세 설계」)
- plugins/claude-harness/hooks/hypothesis-gate.sh — 거름 파이썬 덩어리(`:25-54`)와 판정 지시(`:115`)
- hooks/tests/ledger-intent.sh — 거름 테스트. plannotator 머리 줄 입력을 `nonhuman`으로 단정하는 기존 테스트(`:53-55`)는 이번에 뜻이 바뀌어 같이 고친다
- hooks/tests/gate-hook.sh — 판정 지시 테스트

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-4 · AC-5 — 훅이 실제로 받는 꼴(머리 줄 없음 추정)에서도 plannotator 답을 알아보고, 다른 플러그인 · `[seat]` 깨움은 거른다

## 작업

- 거름 파이썬 종료 코드: 0 거름 · 1 사람 · 3 plannotator 답(머리 줄 없음) · 4 plannotator 답(머리 줄 있음)
- plannotator 답 본문 첫 줄 꼴: `Plannotator Inbox: <제목> (<id>)` 또는 `Plannotator: <이름> (pn-<hex>) …`
- 머리 줄 `The <이름> plugin sent a message:` + 줄바꿈: 이름이 plannotator이고 본문 첫 줄이 위 꼴이면 4, 그 밖은 0
- `[seat] <낱말> …` 줄만으로 된 입력이면 0. 아래에 사람 글이 붙으면 1
- 3 · 4면 판정 지시 append 명령 끝에 ` src=inbox`, `HOOK_DETAIL`을 `inbox:raw` · `inbox:header`(원장 쓰기 실패 상세가 앞선다)
- diff 문구: 「hyp=true 면 gate 값과 상관없이 easy · mid · hard 중 하나 … hyp=false 면 null」(기준 셋은 그대로)
- 지켜야 할 것: 훅은 어떤 실패에도 exit 0 · 프롬프트 원문은 기록 · 원장에 남기지 않는다 · 입력이 깨지면 사람 프롬프트로 본다
- 가린 샘플(가짜 값):
  - `Plannotator Inbox: 예시 스레드 (msg_01TESTTEST)\n[Thread th_test…]\n답: ① 고름\n[for context: read_thread …]`
  - `Plannotator: DESIGN-DOC.md (pn-1a2b3c) — Approved.`
  - `[seat] timeout a-verify=idle/16m b-impl=done/15m`
  - `[seat] cleanup repo=~/x/repo-abc`

## Acceptance Criteria

- `bash hooks/test.sh --since {since}` 통과(검증 세션)
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 빈 입력 · 깨진 입력은 기존 동작(사람으로 봄) 그대로다
  - 비정상 입력: `다른 플러그인 머리 줄 → 출력 없음 · 기록 nonhuman` · `seat 깨움 → 출력 없음 · 기록 nonhuman`
  - 실패 경로: 해당 없음: 원장 쓰기 실패 경로는 바뀌지 않는다
  - 상태 전이: 해당 없음: 재요구 계산을 바꾸지 않는다
  - 동시성: 해당 없음

## 검증 절차

1. 하나 모드: 같은 세션이 테스트를 먼저 커밋하고 구현한다
2. 결과를 `phases/hgf/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정(구현 커밋에서) 금지
- 쌓기만 하는 기록은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다
- 셸 `$(...)` 안에서 `case`를 쓰지 않는다(macOS bash 3.2, 레포 `.claude/rules/non-obvious-patterns.md`)
