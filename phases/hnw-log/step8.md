# Step 8: weekly-run-log-apart

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/harness-gaps/scripts/weekly.sh: `claude -p`를 부르는 줄과 임시 폴더(`WORK`)를 만들고 지우는 줄
- plugins/claude-harness/hooks/lib/rule_log.py: 기록 폴더를 정하는 함수(읽기만)

## 의도

- 채우는 수용 조건: AC-14 — 검증 리뷰의 🟡 [f2e0253-1]을 고친다. 자동 실행의 프롬프트가 사람이 친 신호로 세이지 않게 한다
- `tdd: false` — 이 레포에는 테스트가 없다(하네스 레포 ADR-072).
- 결정 주체: 사용자(2026-12-22). 자동 실행의 기록은 따로 둔다

## 작업

- `plugins/claude-harness/skills/harness-gaps/scripts/weekly.sh`만 고친다
- `claude -p`를 부르는 줄 앞에 환경변수 `CLAUDE_HARNESS_RULE_LOG="$WORK/rule-log"`를 붙인다. 그 호출에만 건다(`export`하지 않는다)
- 그 줄 위에 까닭을 주석 한 줄로 적는다: 이 실행의 프롬프트와 실림 줄이 진짜 규칙 기록에 섞이지 않게 한다
- 그 밖의 줄은 고치지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git diff --numstat`이 그 파일 하나에 더한 줄 2 · 지운 줄 1 안이다
- 장면: 가짜 `claude`(받은 환경변수 `CLAUDE_HARNESS_RULE_LOG` 값을 파일에 적는 스크립트)를 끼워 `weekly.sh`를 돌리면, 적힌 값이 그 실행의 임시 폴더 아래 `rule-log`다. 끼우는 법이 스크립트에 없으면 그 줄을 눈으로 확인하고 미확인이라고 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지.
- `~/.claude` 아래를 읽지 않는다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 개인 기록의 글을 코드 · 주석 · 커밋에 쓰지 않는다.
