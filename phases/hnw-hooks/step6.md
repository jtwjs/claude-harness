# Step 6: whole-read-30kb

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/hnw-2026-12-22/ARCHITECTURE.md: 통째 읽기 훅의 「막는 조건」 · 「막는 법」 줄
- plugins/claude-harness/hooks/lib/whole_read.py · plugins/claude-harness/hooks/whole-read.sh
- plugins/claude-harness/templates/.claude/harness.json: `hooks`의 `$comment` 줄

## 의도

- 채우는 수용 조건: 통째 읽기의 「통째로 읽을 수 있는 파일만 막는다」 — 새 맥락 코드 리뷰 1회차의 🟡 [fc5f70d-1]을 고친다
- 결정: 크기 기준을 100KB에서 30KB로 낮춘다(사용자, 2026-12-22). 읽기 도구는 바이트가 아니라 토큰 수로 잘라서, 100KB 안의 빽빽한 파일은 통째로도 안 읽혔다
- `tdd: false` — 이 레포에는 테스트가 없다(하네스 레포 ADR-072).

## 작업

- `plugins/claude-harness/hooks/lib/whole_read.py`: 크기 기준 상수를 30KB(`30 * 1024`)로 바꾼다. 주석에 까닭 한 줄(읽기 도구는 토큰 수로 자른다)을 적는다. 알림 글에 크기 숫자가 있으면 같이 바꾼다
- `plugins/claude-harness/hooks/whole-read.sh`: 머리 주석의 100KB 두 곳을 30KB로 바꾼다
- `plugins/claude-harness/templates/.claude/harness.json`: `hooks.$comment`의 「100KB 이하」를 「30KB 이하」로 바꾼다. 그 줄의 다른 글자와 다른 줄은 건드리지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `grep -rn '100KB\|100 \* 1024' plugins/claude-harness/hooks plugins/claude-harness/templates/.claude/harness.json`이 0줄
- 장면: 패턴 안 29KB 파일을 `limit`으로 읽으면 막는다(종료 2)
- 장면: 패턴 안 31KB 파일을 `limit`으로 읽으면 지나간다(종료 0, 기록 `pass`)
- 장면 [fc5f70d-1]: 패턴 안 98KB 파일을 `offset 900 · limit 400`으로 읽으면 지나간다
- 장면: phase 2 step 2의 장면이 크기 경계 장면만 빼고 그대로 통과한다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 이 step의 「작업」에 없는 파일은 고치지 않는다. 설계 글(`docs/plans/`)은 검증 세션이 이미 고쳤다.
- `~/.claude` 아래를 읽지 않는다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 개인 기록의 글을 코드 · 주석 · 커밋에 쓰지 않는다.
