# Step 2: log-session-on-start

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-log-2027-01-02/PRD.md: 「무엇을」 · 「수용 조건」의 AC-4
- docs/plans/plugin-log-2027-01-02/ARCHITECTURE.md: 「불변 규칙」의 R-5 · 「코드 지도」의 `hooks/identifier-session.sh`
- .claude/rules/non-obvious-patterns.md: local-shell-no-case-in-subst, local-hook-literal-not-parsed. 첫 파일을 쓰기 전에 읽는다
- plugins/claude-harness/hooks/handoff-take.sh(입력을 셸 내장으로 받는 본보기)
- docs/hook-authoring.md

## 의도

- 채우는 수용 조건: AC-4. 기록 함수는 `HOOK_INPUT`에서 세션을 찾는데, 이 훅은 입력을 담지 않아 세션 칸이 빈다
- `tdd: false`. 까닭: 플러그인에는 테스트를 두지 않는다(ADR-072)

## 작업

- 입력을 python3 검사보다 앞에서 담는다. 그래야 python3이 없어 일찍 끝나도 세션이 남는다
- 프로세스를 더 띄우지 않는다(PRD 「비기능」). `cat`과 파이프 대신 셸 내장 `read`와 `<<<`를 쓴다
- 종료 0 · 출력 없음 · 결과 낱말은 그대로다(R-5)

`plugins/claude-harness/hooks/identifier-session.sh`

지금

````text
command -v python3 >/dev/null 2>&1 || { HOOK_RESULT=nopython; exit 0; }
````

새 글자

````text
IFS= read -r -d '' HOOK_INPUT 2>/dev/null || true   # 기록의 세션 칸과 본체가 같이 쓴다
command -v python3 >/dev/null 2>&1 || { HOOK_RESULT=nopython; exit 0; }
````

`plugins/claude-harness/hooks/identifier-session.sh`

지금

````text
lib/identifier_session.py" 2>/dev/null) || out=error
````

새 글자

````text
lib/identifier_session.py" 2>/dev/null <<<"$HOOK_INPUT") || out=error
````


## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`. typecheck와 build는 이 레포에 없다)
- 장면 `ids-*` 다섯 어긋남 0. 검증 세션이 넘기기 전에 커밋한다. 고치기 전에는 `ids-injected` · `ids-nolist` · `ids-no-python`이 세션 칸에서 실패한다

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
