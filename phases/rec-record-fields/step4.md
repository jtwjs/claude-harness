# Step 4: rule-log-cache-read

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/rec-review-record-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-10
- docs/plans/rec-review-record-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-7 · 「코드 지도」의 `hooks/lib/rule_log.py` · 「상세 설계」의 「규칙 기록의 새 칸」
- docs/plans/rec-review-record-2026-12-23/ADR.md: 리뷰 지적의 규칙 이름 남기기 · 캐시에서 읽은 토큰 칸
- plugins/claude-harness/hooks/lib/rule_log.py: 머리 docstring · `usage` · `judge`
- docs/hook-authoring.md

## 의도

- 채우는 수용 조건: AC-10 — 판정 첫 줄에 캐시에서 읽은 토큰을 남긴다

## 작업

- 바꿀 파일: `plugins/claude-harness/hooks/lib/rule_log.py` 하나
- `usage(rows)`가 `(model, tokens, cache_read)`를 돌려준다. `cache_read`는 `cache_read_input_tokens`의 합(같은 `message.id`는 마지막 줄만)이고, 사용량 칸(`usage` dict)이 든 메시지가 하나도 없으면 `None`이다. `tokens` 계산은 한 글자도 바꾸지 않는다(R-7)
- `judge()`: `out[0]["tokens"]` 다음에, `cache_read`가 `None`이 아니면 `out[0]["cache_read"] = cache_read`
- 머리 docstring의 「판정 줄의 칸」 줄에 `cache_read`를 더한다: 첫 줄에만, 못 쟀으면 칸이 없다
- 가린 샘플(대화 기록의 assistant 줄): `{"message":{"id":"msg_x","role":"assistant","model":"m","usage":{"input_tokens":10,"cache_creation_input_tokens":5,"cache_read_input_tokens":900,"output_tokens":20}}}`

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. typecheck · build는 비어 있다
- tdd: false — 이 레포에는 테스트가 없다(ADR-072). 장면은 scripts/hook-scenes.py 표로 확인한다
- `python3 scripts/hook-scenes.py` 종료 0

## 검증 절차

1. 이 세션(하나 모드)이 위 AC 명령을 실행한다.
2. 아키텍처 체크리스트 대조 — `docs/plans/rec-review-record-2026-12-23/ARCHITECTURE.md`의 「불변 규칙」 · 「경계 · 의존 방향」, `.claude/rules/non-obvious-patterns.md`.
3. 결과는 판정 뒤 `phases/rec-record-fields/index.json`의 해당 step에 적는다:
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 컴퓨터의 실제 리뷰 장부(git 공용 폴더의 `claude-review.json` · `claude-doc-review.json`)와 규칙 기록은 읽기만 한다. 시험 줄은 임시 폴더에 쓴다.
- 머지를 통과 · 멈춤으로 가르는 기준을 바꾸지 않는다. 가드가 놓치는 길을 새로 찾으면 레포 글에는 개수만 적고 내용은 지휘에 메시지로 보낸다.
