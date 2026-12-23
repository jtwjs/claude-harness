# Step 10: fix-id-row-term

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/agents/rule-auditor.md: 「절차」 6

## 의도

- 채우는 수용 조건: AC-9 — 「그 id의 줄」이 근거로 쓰는 줄만 말한다는 것을 한 문장으로 정한다. 글 리뷰 3회차의 지적 하나다. 이유 문장도 제자리로 옮긴다
- tdd: false — 이 레포에는 테스트가 없다(하네스 레포 ADR-072)

## 작업

`plugins/claude-harness/agents/rule-auditor.md` 「절차」 6의 한 줄에서 뒤쪽 문장들의 차례를 바꾸고 문장 하나를 더한다. 적힌 글자만 바꾸고 그 줄의 앞 글자는 그대로 둔다. 지금 글자가 파일과 다르면 고치지 않고 멈춘다.

- 지금: `` `result` 칸이 「답 없음」이나 「모르는 id」인 줄도 근거로 쓰지 않는다. 판정을 받지 못한 줄이다. 늘 실리는 파일의 규칙이 언제나 최근으로 보인다. ``
- 새 글: `` 늘 실리는 파일의 규칙이 언제나 최근으로 보인다. `result` 칸이 「답 없음」이나 「모르는 id」인 줄도 근거로 쓰지 않는다. 판정을 받지 못한 줄이다. 아래의 「그 id의 줄」은 근거로 쓰는 줄만 말한다. ``

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 가 실패 0으로 끝난다
- `grep -c '근거로 쓰는 줄만 말한다' plugins/claude-harness/agents/rule-auditor.md` 가 1이다
- `grep -c '근거로 쓰지 않는다. 늘 실리는 파일의 규칙이' plugins/claude-harness/agents/rule-auditor.md` 가 1이다
- `git diff --numstat -- plugins/claude-harness/agents/rule-auditor.md` 가 `1 1` 로 시작한다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 판정 스크립트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/p6-rule-audit/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 위 한 곳 밖의 줄은 다듬지 않는다.
- 규칙 파일 · `phases/` · `docs/plans/` · 버전 파일은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다.
- 커밋 글과 고치는 글에 사람 이름 · 홈 경로 · 지휘 자리의 글을 쓰지 않는다.
