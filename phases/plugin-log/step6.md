# Step 6: run-acceptance

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-log-2027-01-02/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 ~ AC-6
- docs/plans/plugin-log-2027-01-02/ARCHITECTURE.md: 「불변 규칙」의 R-1 ~ R-6 · 「코드 지도」의 모든 줄
- .claude/rules/non-obvious-patterns.md: local-eval-denied-not-absent. 첫 파일을 쓰기 전에 읽는다

## 의도

- 채우는 수용 조건: AC-1 ~ AC-6을 실제 도구로 돌려 확인한다
- `tdd: false`. 까닭: 플러그인에는 테스트를 두지 않는다(ADR-072)

## 작업

- 검증 세션이 한다. 바꿀 파일은 없다. 명령과 출력을 `summary`에 남긴다
- AC-1: step 1의 두 명령과 장면 `reg-files`
- AC-2 · AC-3: `python3 scripts/hook-scenes.py --records`와 `self_check_records`의 변이
- AC-4: 이 작업 폴더의 `identifier-session.sh`에 가린 시작 입력(`{"hook_event_name": "SessionStart", "session_id": "s-0001"}`)을 흘린다. 홈 · 기록 파일 · 세션 환경 파일은 임시 자리로 돌린다
- AC-5: 괄호가 붙은 지어낸 원장에서 `state --json`
- AC-6: 새 맥락 에이전트가 `misses.md`만 읽고 지어낸 줄 여섯을 가른다. 정답은 주지 않는다. 글이 안 정해서 추측한 곳도 적게 한다
- 마지막에 `python3 scripts/hook-scenes.py` 전체를 한 번 돌린다. 시간에 걸린 실패는 그 장면만 혼자 다시 돌려 가른다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`. typecheck와 build는 이 레포에 없다)
- 위 여섯이 모두 기대와 같다

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 `hook-scenes.py`와 판정 스크립트를 돌리지 않는다
2. `docs/plans/plugin-log-2027-01-02/ARCHITECTURE.md` 「불변 규칙」과 바뀐 줄을 견준다
3. 결과는 검증 세션이 `phases/plugin-log/index.json`의 이 step에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `scripts/hook-scenes.py`는 검증 세션만 고친다
- `dotfiles/**`와 `track_ledger.py`를 고치지 않는다
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외이고, 거기서도 고치지 않는다
- 적힌 새 글자를 다듬지 않는다. 「지금」의 글자가 그 파일에 정확히 한 번 나오지 않으면 멈추고 알린다
