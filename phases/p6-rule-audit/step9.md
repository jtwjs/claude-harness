# Step 9: fix-no-answer-rows

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/agents/rule-auditor.md: 「절차」 6
- plugins/claude-harness/hooks/lib/rule_log.py: `답 없음` 을 grep으로 찾아 그 줄과 앞뒤 다섯 줄(기록이 `result` 칸에 무엇을 적는지)

## 의도

- 채우는 수용 조건: AC-9 — 지울 후보의 근거는 그 규칙이 판정되거나 거절된 날이다. 판정을 못 받은 줄을 근거로 세지 않는다. 글 리뷰 2회차에서 남은 지적 하나다
- tdd: false — 이 레포에는 테스트가 없다(하네스 레포 ADR-072)

## 작업

`plugins/claude-harness/agents/rule-auditor.md` 「절차」 6의 한 곳을 바꾼다. 적힌 글자만 바꾸고 그 줄의 다른 글자는 그대로 둔다. 지금 글자가 파일과 다르면 고치지 않고 멈춘다.

- 지금: `` `file` 칸만 있는 줄(파일이 실린 기록)은 근거로 쓰지 않는다. ``
- 새 글: `` `file` 칸만 있는 줄(파일이 실린 기록)은 근거로 쓰지 않는다. `result` 칸이 「답 없음」이나 「모르는 id」인 줄도 근거로 쓰지 않는다. 판정을 받지 못한 줄이다. ``

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 가 실패 0으로 끝난다
- `grep -c '답 없음' plugins/claude-harness/agents/rule-auditor.md` 가 1이다
- `git diff --numstat -- plugins/claude-harness/agents/rule-auditor.md` 가 `1 1` 로 시작한다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 판정 스크립트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/p6-rule-audit/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 위 한 곳 밖의 줄은 다듬지 않는다.
- 규칙 파일 · `phases/` · `docs/plans/` · 버전 파일은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다.
- 커밋 글과 고치는 글에 사람 이름 · 홈 경로 · 지휘 자리의 글을 쓰지 않는다.
