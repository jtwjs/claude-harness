# Step 10: run-slim-bodies-through-readers

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/pr-body-2026-12-25/PRD.md: 「수용 조건」의 AC-3, AC-4, AC-14, AC-15, AC-16
- plugins/claude-harness/hooks/lib/pr_merge_ok.py 의 남은 항목 세는 함수와 Risk Score 읽기
- plugins/claude-harness/skills/conductor/scripts/merge_checks.py 의 후보 줄 읽는 함수

## 의도

- 채우는 수용 조건: AC-3, AC-4, AC-14, AC-15, AC-16 — 줄여서 한 번 접은 글을 고치지 않은 가드와 머지 뒤 점검이 앞과 같이 읽는지를 실제 함수에 넣어 본다. 리뷰 앞의 실제 환경 step이다

## 작업

`kind: "measure"`, tdd: false — 사유: 바꿀 파일이 없는 측정 step이다. 검증 세션이 돈다.

아래 글을 만들어 두 함수와 Risk Score 읽기에 넣고, 명령과 결과를 `summary`에 남긴다.

1. step 7의 본문 틀로 쓴 글 셋: 볼 것이 없음 · 볼 것 둘 중 하나 체크 · 채우지 않은 틀. 기대: 남은 항목 0 · 1 · 1이고, 채우지 않은 틀은 Risk Score 머리 줄을 못 찾고 후보 0줄이다
2. 같은 내용을 절마다 접은 글(앞 꼴)과 한 번 접고 작은 제목을 둔 글(새 꼴). 회고에는 후보 줄 둘과, 그 말이 든 `####` 제목 아래 목록 줄 하나를 둔다. 기대: 두 꼴의 남은 항목 수 · Risk Score · 후보 줄이 같다
3. 새 꼴의 글에 이 브랜치의 규칙 글 diff를 `-U0`으로 뽑아 「변경 사항」 뒤에 접어 넣은 글. 기대: 남은 항목 수 · Risk Score · 후보 줄이 2와 같다
4. 채우지 않은 깔아 주는 틀. 기대: 남은 항목 0 · Risk Score 머리 줄 없음 · 후보 0줄
5. 옛 말이 남았는지: `grep -rnE '「위험」 절|회고 전체와|결정마다 고른 안 · 이유|접힌 「회고」 안에|네 칸과 Risk Score' plugins/` 가 0줄. 찾은 글자와 범위를 summary에 적는다
6. 가드와 점검 코드가 안 바뀌었는지: `git diff --name-only origin/main...HEAD -- plugins/claude-harness/hooks plugins/claude-harness/skills/conductor/scripts` 가 빈 출력
7. 새 꼴의 글을 GitHub 마크다운 API(`gh api markdown -f mode=gfm`)로 그려 접힌 글 안에 `<h3>` 넷과 `<ul>`이 나오는지 본다. PR 글을 고치기 전에 접는 꼴이 깨지지 않는지 미리 보는 것이다

## Acceptance Criteria

- 1~7의 결과가 기대와 같다. 하나라도 다르면 실패로 적고 수정 step을 더한다
- `bash scripts/syntax-check.sh` 종료 0

## 검증 절차

1. 검증 세션이 돌리고 `phases/pr-body/index.json`의 이 step `summary`에 명령과 결과를 적는다.

## 금지사항

- 이 step에서 플러그인 파일을 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다.
