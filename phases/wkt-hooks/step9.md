# Step 9: shared-commit-dot

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「상세 설계」의 「공유 파일 커밋(`shared-commit`)」 가운데 「경로 인자를 푸는 법」 줄
- docs/plans/wkt-2026-12-24/PRD.md: 「수용 조건」의 AC-44
- 하네스 레포 docs/hook-authoring.md (통째로)
- plugins/claude-harness/hooks/lib/shared_commit.py
- plugins/claude-harness/hooks/shared-commit.sh
- plugins/claude-harness/docs/worktrees.md: 「훅이 막는 것과 못 보는 것」

## 의도

- 채우는 수용 조건: AC-44. 같은 호출에서 공유 파일을 `git rm` · `git mv` 한 뒤 커밋에 레포 맨 위를 가리키는 경로(`.` · `./`)를 주면 지나간다. 검증 세션이 장면 셋으로 재현했다(지휘가 고치기로 정함, 2026-12-24)
- 막는 대상은 그대로다. 커밋에 준 폴더 인자와 앞선 지우기 · 옮기기를 잇는 법만 바꾼다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072). 수용 조건은 검증 세션이 장면으로 돌려 확인한다

## 작업

- `hooks/lib/shared_commit.py`: 커밋에 준 경로가 레포 맨 위(`.` · `./` · 맨 위의 절대 경로)일 때도, 같은 호출의 앞선 `git rm` · `git mv`가 건드린 공유 파일이 그 경로 아래에 있으면 막는다
- 지금 통과하는 것은 그대로 통과해야 한다: 공유 파일이 없는 폴더를 지우고 `git commit .` · 하위 폴더로 옮겨 간 뒤 그 폴더 밖의 공유 파일을 지우고 `git commit .`(그 폴더만 커밋한다) · 보통 파일만 고치고 `git commit .`
- 놓치는 길은 여기까지 고친다(지휘). 같은 꼴을 더 찾으면 고치지 않고 끝 메시지에 적는다
- 막는 범위를 넓히지 않는다. 넓어지는 곳이 보이면 구현하지 않고 검증 세션에 알린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포에는 타입 검사 · 빌드 명령이 없다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조: `docs/plans/wkt-2026-12-24/ARCHITECTURE.md`의 「경계와 의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wkt-hooks/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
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
