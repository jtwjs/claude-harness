# Step 7: reflect-read-new-kinds

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/p6-structure-rules-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-3 (제목을 grep으로 찾아 그 줄만 연다)
- plugins/claude-harness/skills/sdd/references/reflect.md: `되풀이 어김` 을 grep으로 찾아 그 줄과 아래 다섯 줄
- plugins/claude-harness/agents/rule-auditor.md: 「절차」 5와 「출력」 2

## 의도

- 채우는 수용 조건: AC-8 — 감사가 「전제 바뀜」을 냈을 때 회고 글이 그 결과를 읽을 갈래를 둔다. 감사의 「없음」을 못 한 감사로 읽지 않는다(R-3)
- tdd: false — 이 레포에는 테스트가 없다(하네스 레포 ADR-072)

## 작업

`plugins/claude-harness/skills/sdd/references/reflect.md` 「되풀이 어김」 아래 갈래에서 세 곳을 바꾼다. 적힌 글자만 바꾸고 그 줄의 다른 글자는 그대로 둔다. 지금 글자가 파일과 다르면 고치지 않고 멈춘다.

1. 지금: `「부딪힘」이나 「레포와 다름」으로 나오면 규칙이 틀린 것이다.`
   새 글: `「부딪힘」 · 「레포와 다름」 · 「전제 바뀜」으로 나오면 규칙이 틀린 것이다.`
2. 지금: `「겹침」뿐이거나, 표가 왔는데 그 줄이 표에도 넘친 줄에도 없으면 규칙이 맞는 것이다.`
   새 글: `「겹침」뿐이거나, 감사가 「없음」으로 끝났거나, 표가 왔는데 그 줄이 표에도 넘친 줄에도 없으면 규칙이 맞는 것이다.`
3. 지금: `감사가 표 없이 끝났거나,`
   새 글: `감사가 표도 「없음」도 없이 끝났거나,`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 가 실패 0으로 끝난다
- `grep -c '전제 바뀜' plugins/claude-harness/skills/sdd/references/reflect.md` 가 1이다
- `grep -rn '표 없이 끝' plugins/ | wc -l` 이 0이다
- `git diff --numstat -- plugins/claude-harness/skills/sdd/references/reflect.md` 가 `3 3` 으로 시작한다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 판정 스크립트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/p6-rule-audit/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 위 세 곳 밖의 줄은 다듬지 않는다.
- 규칙 파일 · `phases/` · `docs/plans/` · 버전 파일은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다.
- 커밋 글과 고치는 글에 사람 이름 · 홈 경로 · 지휘 자리의 글을 쓰지 않는다.
