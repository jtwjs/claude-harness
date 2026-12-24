# Step 5: real-env

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/wkt-2026-12-24/PRD.md: 「무엇을」 · 「수용 조건」의 AC-13 ~ AC-18 · AC-20 · AC-31 · AC-39 ~ AC-42 · AC-51 · AC-52 · AC-30 · AC-35
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「테스트 전략」 · 「불변 규칙」의 R-5 · R-6

## 의도

- 채우는 수용 조건: 이 PR의 AC를 장면으로 돌린 증거
- `kind: measure`. 검증 세션이 돈다. 구현 세션에 넘기지 않는다

## 작업

- 임시 레포에 본 클론 · 역할 워크트리 · 임시 워크트리 · phase 워크트리 · `.worktreeinclude` · 무시된 환경 파일을 만들어 `new` · `copy` · `check` · 현황 스크립트를 돌린다
- AC-16: 환경 파일의 값과 변수 이름에 표식 글자를 넣고, 모든 출력(표준 출력 · 표준 오류)과 훅 기록에서 그 글자를 찾는다. 0건이어야 한다. 찾은 줄 수와 읽은 줄 수를 같이 낸다
- AC-30 · AC-35: 실제 스크립트 이름으로 `new`가 훅 「읽지 않고 열기」에 걸리고 `check` · `copy`는 안 걸리는지 본다
- Claude Code의 `.worktreeinclude` 복사가 셸로 부른 `git worktree add`에도 걸리는지, 있는 파일을 덮는지 한 번 돌려 본다(모름을 닫는다). 결과를 `summary`에 적는다
- `summary`에 실행한 명령(백틱) · 돌린 장면 수 · 통과 수 · 못 돌린 AC(「미확인」)를 남긴다. 실패를 찾으면 수정 step을 만든다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포에는 타입 검사 · 빌드 명령이 없다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조: `docs/plans/wkt-2026-12-24/ARCHITECTURE.md`의 「경계와 의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wkt-scripts/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `plugins/claude-harness/templates/.claude/rules/**` · 템플릿 스택 규칙 · 장부 틀 · `CLAUDE.md.tmpl`)은 고치지 않는다(R-8).
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지난 세션에서 본 명령의 원문을 파일과 커밋에 쓰지 않는다(R-7). 이 묶음이 어디서 온 생각인지도 쓰지 않는다. 우리 말로 이유만 쓴다.
- 테스트 파일을 새로 쓰지 않는다(R-6, 이 레포의 ADR-072).
