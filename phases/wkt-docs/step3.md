# Step 3: old-places-sdd-init

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/wkt-2026-12-24/PRD.md: 「무엇을」 · 「수용 조건」의 AC-21
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-8 · R-9 · 「코드 지도」의 `implement.md` · `harness-init/SKILL.md` · `track-common.md` 행 · 「상세 설계」의 「옛 자리 표」
- docs/plans/wkt-2026-12-24/ADR.md: ADR-117 「결과」(phase 세션이 트랙 워크트리에 하던 커밋이 막힌다)
- plugins/claude-harness/docs/worktrees.md (통째로)
- plugins/claude-harness/skills/sdd/references/implement.md (통째로)
- plugins/claude-harness/skills/harness-init/SKILL.md (통째로)
- plugins/claude-harness/docs/track-common.md (통째로)

## 의도

- 채우는 수용 조건: AC-21. `sdd` · `harness-init` · 공통 글의 옛 자리를 「옛 자리 표」대로 고친다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072). 수용 조건은 검증 세션이 장면으로 돌려 확인한다

## 작업

- `implement.md` 13 ~ 21(「병렬 갈래」): 있는 줄은 남긴다. 2번에 「만들기 전에 `${CLAUDE_PLUGIN_ROOT}/docs/worktrees.md`를 통째로 읽는다」를 더한다. 5번 뒤에 「합친 뒤의 리뷰 수정은 트랙 worktree에서 연 구현 세션이 한다. phase worktree의 세션은 트랙 worktree에 쓰지 못한다」를 더한다. 「묶은 명령으로 만든다」는 적지 않는다(R-9, 셋째 PR)
- `implement.md` 41(「닫기」): 「작업 폴더는 지우지 않는다. 지휘가 「작업의 끝」대로 지운다」를 「작업 폴더는 지우지 않는다. 역할 워크트리는 남고, 지휘가 「작업의 끝」대로 phase 워크트리와 임시 워크트리만 지운다」로 고친다
- `harness-init/SKILL.md` 140: 있는 문장은 남기고 두 문장을 더한다. 「부르기 전에 `${CLAUDE_PLUGIN_ROOT}/docs/worktrees.md`를 통째로 읽는다」 · 「끝나면 그 폴더를 `git worktree remove`로 지운다」. 공유 파일 목록 인터뷰 줄은 적지 않는다(둘째 PR)
- `track-common.md` 32: 있는 문장은 남기고 「부탁에 적을 것은 `${CLAUDE_PLUGIN_ROOT}/docs/worktrees.md` 「소유 경로 밖 부탁」을 따른다」를 더한다. 절 이름은 step 1이 쓴 한 장의 실제 제목 글자와 맞춘다
- 이 세 파일에서 그 밖의 줄은 고치지 않는다
- 글은 이 레포의 다른 플러그인 글과 같은 말투로 쓴다: 한 문장에 사실 하나 · 조건을 앞에 · 같은 말은 같은 뜻으로만. 워크트리의 종류 이름은 ARCHITECTURE 「상세 설계」의 「워크트리의 종류를 가리는 법」의 이름을 그대로 쓴다
- 플러그인 글에서 하네스 레포의 개발 쪽 파일을 가리킬 때는 앞에 「하네스 레포」를 붙인다
- 「옛 자리 표」의 줄 번호는 작업을 시작한 때의 것이다. 줄 번호가 안 맞으면 표의 「지금 말」 칸의 글자로 그 줄을 찾는다. 글자로도 못 찾으면 고치지 않고 검증 세션에 알린다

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
