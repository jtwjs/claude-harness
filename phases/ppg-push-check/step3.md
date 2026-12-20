# Step 3: command-check

## 읽어야 할 파일

- CLAUDE.md · docs/hook-authoring.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/ppg-2026-12-20/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1 · AC-4 · AC-5 · AC-9 · AC-10 · AC-12 · AC-15
- docs/plans/ppg-2026-12-20/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-3 · R-6 · 「명령 검사」 · 「알림」
- docs/plans/ppg-2026-12-20/ADR.md: push 검사 방법 · 훅이 안 들어간 세션 · 세션 도중 훅이 빠진 push
- plugins/claude-harness/hooks/identifier-check.sh · plugins/claude-harness/hooks/lib/identifier_check.py(`scan_command` 아래 전부) · plugins/claude-harness/hooks/lib/identifier_session.py(표시 자리)

## 의도

- 채우는 수용 조건: AC-1 · AC-4 · AC-5 · AC-9 · AC-10 · AC-12 · AC-15. 명령 검사가 세션에 훅이 있는지에 따라 다르게 본다

## 작업

- `identifier-check.sh`: 훅 입력의 `session_id`로 표시 파일을 보고 본체에 `--hook on` 또는 `--hook off`를 넘긴다. 표시 자리는 `identifier_session.py`와 한 곳에서 정한다. 번호가 없거나 이상하면 off다
- 건너뛰는 글자(on · off 모두): push가 든 명령(`is_outgoing`의 push 판정과 같은 기준)에서 명령 글자 전체를 본다. 다섯 종류: 훅을 끄는 push 옵션과 그 줄임(`--no-veri`부터) · git 설정 환경 변수(`GIT_CONFIG_COUNT` · `_KEY_` · `_VALUE_` · `_PARAMETERS`) · 환경 비우기(`env -i` · `env -` · `--ignore-environment` · `sudo`) · 훅 설정(`hook.<이름>.enabled` · `.command` · `.event`) · 낮은 단계 전송 명령(`send-pack` · `http-push`, push 글자가 없어도)
- on: 그다음 지금의 명령 읽기를 그대로 돌려 식별자가 걸리면 막는다. push 대상을 못 읽은 오류는 그 조각만 넘기고 나머지를 계속 본다. 「커밋 뒤 push」는 막지 않는다
- off: 고른 push 조각이 하나라도 있으면 명령 전체가 ARCHITECTURE 「명령 검사」의 정해진 꼴과 맞아야 한다. 안 맞으면 막고 그 꼴을 알린다. 맞으면 같은 절의 조건(로컬 브랜치 · 같은 이름의 태그 · 같이 내보내는 git 설정 · 원격 있음)을 보고, 커밋과 새 이름을 pre-push와 같은 기준으로 본다
- off에서 push 글자가 따옴표나 heredoc 안에만 있으면 지금의 안전망을 그대로 쓴다
- 리다이렉트 전용 알림(`RedirectInPush`)과 「커밋과 push를 나눠 부른다」 알림을 걷는다. 새 알림은 까닭 한 줄 · 다음 일 한 줄이다. 오류 알림은 「한 번 다시 부르고, 또 나면 사람에게 알린다」다
- gh PR · 이슈 글 검사(`check_gh_text` · `check_body_file` · `raw_exits`의 gh 쪽)와 `--contract-unreadable`의 동작과 알림은 바꾸지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션 장면: 다섯 종류가 명령 전에 막힘 · 표시 없는 세션의 정해진 꼴과 그 밖의 꼴 · gh 글 명령의 전후가 같음 · 실제 push 명령 749개에서 새로 막힘 14개 이하 · 식별자가 있는데 전에 막혔고 지금 통과하는 입력 0개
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
