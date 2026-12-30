# Step 5: review-round-1

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음 `scripts/hook-scenes.py`로 본다. 장면은 검증 세션이 넘기기 전에 커밋한다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-9
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: ADR-137의 「D9 지킴의 자리」
- plugins/claude-harness/hooks/lib/rule_log.py의 `seen_files`
- plugins/claude-harness/records.json의 규칙 기록 「판정」 종류

## 의도

- 채우는 수용 조건: AC-9 · AC-8. 새 세션 코드 리뷰 1회차의 제안 셋(6cc7bfe-1 ~ 6cc7bfe-3)을 고친다. 파일이 조용히 빠지는 일과, 읽는 쪽이 칸의 뜻을 잘못 아는 일을 막는다

## 작업

- `seen_files`: 조각마다 앞뒤의 빈칸과 백틱을 같이 떼고 나서 줄 번호를 뗀다. 다른 칸(어김 · 모름의 자리)을 읽는 법은 바꾸지 않는다
- `records.json`의 「판정」 종류 글 둘. `version`은 5 그대로 둔다(5는 아직 나가지 않았다). 다른 종류의 `dir`은 고치지 않는다
  - `dir`: 「폴더 이름. 훅 기록의 repo와 같은 법이다. source가 script인 줄은 판정한 레포 최상위 폴더의 이름이다. 있을 때만」
  - `values.why`의 「id 없음」: 「레포의 규칙 파일에 id가 붙은 규칙이 하나도 없다. 규칙 폴더가 없는 때와, 꼴이 틀린 id만 있는 때도 든다. 이 레포에서는 지침을 못 잰다」

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `python3 scripts/hook-scenes.py`에서 어긋남 0(검증 세션이 돌린다). 넘기기 전에 `jdg-files-backtick`이 실패한다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/judge-rows/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 주고 `CLAUDE_HARNESS_RULE_LOG`는 비운다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
