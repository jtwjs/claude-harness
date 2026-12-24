# Step 3: compact-notice-doc-path

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/reload-2026-12-24/PRD.md: 「무엇을」 · 「수용 조건」의 AC-14 · AC-15 · AC-16 · AC-25
- docs/plans/reload-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-7 · 「코드 지도」의 `rule_log.py` · 「상세 설계」의 「압축 뒤 안내 (`rule_log.py`)」
- plugins/claude-harness/hooks/lib/rule_log.py 의 `stage_and_skills` · `reload_text` · `names_fit` · `after_compact`
- plugins/claude-harness/hooks/lib/stage_reread.py 의 `needed` (step 2가 만든 것)

## 의도

- 채우는 수용 조건: AC-14 · AC-15 · AC-16 · AC-25 — 압축 뒤 안내에 지금 단계 글의 절대 경로 줄을 싣는다
- tdd: false — 이 레포에는 테스트가 없다(ADR-072). 확인은 검증 세션이 먼저 커밋한 장면(`scripts/hook-scenes.py`)의 실행 출력으로 한다.

## 작업

- `after_compact`가 `stage_reread.needed(transcript_path)`로 읽을 글을 얻는다. 못 얻으면(예외 포함) 줄 없이 지금처럼 낸다
- 줄의 글자: `지금 단계의 글: <절대 경로 · 여럿이면 " · "로 잇는다> — 파일을 고치거나 커밋하기 전에 읽기 도구로 통째로 읽는다.` 자리는 「지금 단계:」 줄 바로 아래이고, 그 줄이 없으면 머리 줄 바로 아래다
- `reload_text`에 인자 하나를 더해 이 줄을 받는다. 본문을 넣을지 재는 길이와 이름 수를 재는 길이에 이 줄이 같이 들어가야 한다(R-7). 줄이 하나라도 있으면 다른 글이 없어도 안내를 낸다
- 「지금 단계:」 줄과 `stage_and_skills`는 고치지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `python3 scripts/hook-scenes.py` 종료 0 — 검증 세션이 돌린다. 검증 세션이 더한 `acn-` 장면이 통과한다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/reload-2026-12-24/ARCHITECTURE.md`의 「경계·의존 방향」과 「불변 규칙」.
3. 결과는 검증 세션이 `phases/reload/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지. 이 레포에서 테스트 파일에 해당하는 것은 `scripts/hook-scenes.py`다. 구현 세션은 이 파일을 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 커밋하기 전에 더한 줄에 사람 이름 · 개인 컴퓨터의 실제 경로가 없는지 본다. 이 레포는 공개돼 있다.
