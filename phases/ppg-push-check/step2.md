# Step 2: session-inject

## 읽어야 할 파일

- CLAUDE.md · docs/hook-authoring.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/ppg-2026-12-20/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-6 · AC-7 · AC-8 · AC-11 · AC-13 · AC-14 · AC-15
- docs/plans/ppg-2026-12-20/ARCHITECTURE.md: 「불변 규칙」의 R-4 · R-5 · R-7 · R-8 · 「세션 시작 훅」 · 「공통 관심사」
- docs/plans/ppg-2026-12-20/ADR.md: 훅을 넣는 자리
- plugins/claude-harness/hooks/hooks.json · plugins/claude-harness/hooks/identifier-pre-push.sh(step 1이 만든 것) · plugins/claude-harness/hooks/lib/paths.py의 `private_list` · plugins/claude-harness/hooks/identifier-check.sh(목록 자리 정하는 줄)

## 의도

- 채우는 수용 조건: AC-6 · AC-7 · AC-8 · AC-11 · AC-13 · AC-14 · AC-15. pre-push를 Claude 세션에만 넣는다

## 작업

- `plugins/claude-harness/hooks/lib/identifier_session.py`와 껍데기 `plugins/claude-harness/hooks/identifier-session.sh`를 만들고 `hooks.json` `SessionStart`에 등록한다(matcher 없음, timeout 10). 머리 주석 틀을 채운다
- 입력: 표준 입력 JSON의 `session_id`. 환경의 `CLAUDE_ENV_FILE`. 목록 자리는 `CLAUDE_PRIVATE_WORDS`가 있으면 그 경로, 없으면 `paths.py private-list`다
- 순서는 ARCHITECTURE 「세션 시작 훅」 1~5 그대로다. 이 훅은 어떤 경우에도 세션을 막지 않고 종료 0이다. 넣지 못하면 표시가 없으니 명령 검사가 엄하게 본다
- 설정 이름은 `claude-harness-identifiers`다. `hook.<이름>.command` · `.event`(pre-push) · `.enabled`(true)와 `hook.pre-push.enabled`(true) 넷을 넣는다. 확인은 임시 레포에서 같은 환경으로 `git hook list pre-push`를 돌려, 이름만 있는 줄이 나오는지로 본다(꺼진 훅은 앞에 다른 글자가 붙는다). 임시 레포는 지운다
- 셸 조각의 규칙: Bash 명령마다 명령 앞에서 돈다. bash와 zsh에서 같게 돈다 · `GIT_CONFIG_COUNT`가 비었거나 숫자가 아니면 0으로 본다 · 이미 같은 명령 값이 우리 번호에 있으면 더하지 않는다 · 앞의 번호를 바꾸지 않는다 · 출력이 없다 · 임시 변수를 남기지 않는다
- 설정 명령의 값: 훅 파일이 없으면 「세션을 다시 연다」 안내를 표준 오류에 쓰고 종료 1, 있으면 `exec bash <훅 파일> --list <목록> --home <홈>`. git이 뒤에 원격 이름과 URL을 붙인다. 경로의 공백 · 작은따옴표 · 한글이 있어도 돈다(안쪽은 sh, 바깥은 셸 조각이라 따옴표를 두 번 감싼다)
- 표시: `~/.claude/harness-push-check/<session_id>`. 번호에 영문 · 숫자 · `-` · `_` 밖의 글자가 있으면 넣지도 표시하지도 않는다
- 훅 기록에 `identifier-session`으로 injected · nolist · nogit(설정 훅을 모름) · nopython · error 중 하나를 남긴다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션 장면: 목록 없음이면 환경 파일과 출력이 비어 있음 · 이미 쓰는 설정이 남음 · 두 번 넣어도 한 벌 · 흉내 낸 옛 git이면 표시 없음 · 훅 파일이 사라지면 안내와 함께 막힘 · 공백과 따옴표가 든 경로 · 목록을 지우고 다시 연 세션은 통과
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072)

## 검증 절차

1. 구현 세션은 커밋 전에 `bash scripts/syntax-check.sh`만 돌린다(문법 검사다). 장면은 검증 세션이 임시 레포와 지어낸 목록으로 돌린다. 실제 원격에 push하지 않는다
2. 검증 세션이 ARCHITECTURE 「불변 규칙」과 견준다
3. 결과는 검증 세션이 `phases/ppg-push-check/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 만들기 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
- 사용자의 git 전역 설정 · 레포의 git 설정 · `.claude/rules/` · `CLAUDE.md`를 고치지 않는다
- 공개 레포다. 사람 이름 · 홈 절대 경로 · 실제 식별자를 쓰지 않는다. 검사를 비껴가는 명령 꼴은 코드의 정규식과 알림에 꼭 필요한 만큼만 쓰고, 주석 · 커밋 글에는 종류로만 쓴다
