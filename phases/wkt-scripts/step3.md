# Step 3: command-lines

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/wkt-2026-12-24/PRD.md: 「무엇을」 · 「키워드」
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「코드 지도」의 `docs/worktrees.md` · `docs/terms.md` · `dispatch.md` · `implement.md` 행 · 「상세 설계」의 「환경 파일 스크립트」 · 「옛 자리 표」의 `dispatch.md` 116 · `implement.md` 13~21 행
- plugins/claude-harness/docs/worktrees.md (통째로)
- plugins/claude-harness/docs/terms.md (통째로)
- plugins/claude-harness/skills/conductor/references/dispatch.md (통째로)
- plugins/claude-harness/skills/sdd/references/implement.md (통째로)
- plugins/claude-harness/scripts/worktree_files.py(실제 인자)

## 의도

- 채우는 수용 조건: 없음(글의 명령 줄을 실제 스크립트와 맞춘다. AC-13 · AC-15의 명령을 글이 가리키게 한다)
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072). 수용 조건은 검증 세션이 장면으로 돌려 확인한다

## 작업

- `docs/worktrees.md`: 만드는 명령을 묶은 명령으로 바꾼다(`python3 "$(claude-harness root)/scripts/worktree_files.py" new <폴더> <새 브랜치> [<기준>]`). 새 작업을 시작하는 절차의 「환경 파일을 견준다」 단계에 `check` 명령과 「다름」 · 「없음」을 받았을 때 할 일(덮어쓰지 않는다 · 일부러 다르게 둔 값인지 본다 · 빠진 것은 `copy`)을 적는다. 직접 부른 `git worktree add`는 한 장을 읽은 세션이면 막히지 않고, 빠진 복사는 `check`와 현황이 「없음」으로 잡는다고 적는다
- `dispatch.md` 116: 명령 줄을 `new`로 바꾼다
- `implement.md` 「병렬 갈래」 2번: 「묶은 명령으로 만든다」는 문장과 명령을 더한다
- `docs/terms.md`: 낱말 둘을 더한다(묶은 명령 · 원본). 뜻은 PRD 「키워드」의 뜻이다
- 명령의 인자는 step 1이 만든 스크립트의 실제 인자와 글자까지 같게 쓴다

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
