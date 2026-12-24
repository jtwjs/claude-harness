# Step 7: phase-cleanup-and-rebuild

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/wkt-2026-12-24/PRD.md: 「수용 조건」의 AC-21 · AC-55
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-8 · R-9 · 「상세 설계」의 「현황 스크립트」(지울 목록 줄만)
- plugins/claude-harness/docs/worktrees.md (통째로)
- plugins/claude-harness/skills/conductor/references/session-end.md (통째로)

## 의도

- 채우는 수용 조건: AC-21 · AC-55. step 6 뒤에 찾은 빈틈 가운데 계약 파일과 상관없는 둘을 고친다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072)

## 작업

`plugins/claude-harness/docs/worktrees.md`

- 9절 phase 워크트리의 조건 셋 아래에 더한다(지휘, 2026-12-24): 「부모 워크트리에 상태 파일이 없으면(마무리 때 지운다) 첫째 조건 대신 부모 브랜치의 PR이 머지됐는지를 PR 번호로 본다. 둘째와 셋째 조건은 그대로 다 채워야 한다. 부모 브랜치가 이미 지워져 둘째를 볼 수 없으면 지우지 않고 사람에게 알린다」. 이 길은 손으로 치울 때만 쓴다고 적는다
- 3절의 「받기 전에 지금 커밋을 적어 둔다」 줄과 3번: 적어 둔 커밋이 설치물을 만든 때의 것일 때만 그 커밋과 견준다. 정리 절차가 역할 워크트리를 이미 기준 브랜치의 끝으로 옮겨 두었거나 설치물을 만든 커밋을 모르면, 견주지 않고 셋(설치물 · 생성물 · 빌드 결과)을 다 다시 만든다

`plugins/claude-harness/skills/conductor/references/session-end.md` 「작업의 끝」 3번

- 남은 phase worktree 줄에 한 마디를 잇는다: 상태 파일이 없을 때의 길도 한 장 「치우는 법」을 따른다. 조건을 여기에 다시 적지 않는다

- 이 두 파일의 그 밖의 줄은 고치지 않는다. 한 장 5절과 `tracks.md` 틀은 건드리지 않는다(계약 파일을 어디서 고치는지는 사용자의 답을 기다린다)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포에는 타입 검사 · 빌드 명령이 없다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조: `docs/plans/wkt-2026-12-24/ARCHITECTURE.md`의 「경계와 의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wkt-docs/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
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
