# Step 12: review-fixes

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/wkt-2026-12-24/PRD.md: 「수용 조건」의 AC-21 · AC-55
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-8 · R-9
- plugins/claude-harness/docs/worktrees.md (통째로)
- plugins/claude-harness/skills/conductor/references/dispatch.md (통째로)
- plugins/claude-harness/skills/harness-init/SKILL.md: 「업그레이드」에서 워크트리를 말하는 줄과 그 앞뒤
- plugins/claude-harness/skills/sdd/references/implement.md: 「병렬 갈래」
- plugins/claude-harness/templates/.claude/references/tracks.md (통째로)

## 의도

- 채우는 수용 조건: AC-21 · AC-55. 새 맥락 글 리뷰(1회차)가 짚은 🟡 넷과 🟢 셋을 고친다. 🟡 가운데 「PR이 여럿인 작업의 다음 브랜치」는 지휘의 답을 기다려 이 step에 넣지 않는다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072)

## 작업

- 🟡 새 브랜치를 누가 여나. `dispatch.md` 「트랙 세션 열기」 1번은 지휘가 「새 작업을 시작하는 절차」대로 새 브랜치만 연다고 하고, 한 장 3절은 그 워크트리에서 일할 세션이 한다고 한다. 지휘가 먼저 브랜치를 열면 세션이 3절 1번에서 멈춘다. 이렇게 맞춘다
  - 한 장 3절 머리: 지휘가 세션을 여는 작업이면 1번과 2번은 지휘가 세션을 열기 전에 하고, 열린 세션은 3번과 4번을 한다. 지휘가 없으면 그 워크트리의 세션이 넷을 다 한다. 「2절의 명령으로 방금 만든 워크트리」 줄은 그대로 두되, 앞 문장과 겹치는 말은 줄인다
  - `dispatch.md` 그 줄: 「그 글 「새 작업을 시작하는 절차」의 1번과 2번을 지휘가 한다(남은 것 확인 · 새 브랜치). 3번과 4번은 열린 세션이 한다」
- 🟡 `harness-init/SKILL.md`의 업그레이드 줄: 이 PR이 더한 「끝나면 그 폴더를 `git worktree remove`로 지운다」는 push하지 않은 업그레이드 커밋을 잃을 수 있다. 이렇게 고친다: 따로 만들 때 새 브랜치를 같이 만든다(`git worktree add -b chore/harness-<버전> …`). 끝나면 폴더만 지우고 그 브랜치는 남긴다. 브랜치 없이 만들었으면 지우지 않고 사용자에게 알린다. `worktree remove`가 거절하면 `--force`를 쓰지 않는다
- 🟡 한 장 8절 첫 문단: 고치는 쪽을 `dispatch.md` 「소유 경로 밖 변경 요청」의 판정과 맞춘다. 직접 고치지 않고 지휘에 부탁하는 것은 그대로다. 지휘가 판정한다. 승인하면 부탁한 쪽이 자기 PR에 넣어 고치고, 그 밖에는 그 경로를 맡은 역할이나 `shared`가 고친다. 판정 표는 그 글이 정본이라 여기에 옮기지 않고 가리킨다. 부탁에 적는 셋은 고치지 않는다
- 🟡 한 장 1절과 5절의 본 클론: 「본 클론은 최신 유지와 릴리스에만 쓰고 비워 둔다」와 「`shared`가 없으면 본 클론에서 `chore/<주제>` 브랜치를 따」가 부딪친다. 뒤의 줄이 `shared`가 없을 때만의 예외라고 적는다. 머지되면 지휘가 본 클론을 기준 브랜치로 되돌리고 그 브랜치를 지운다고 적는다. 5절의 「레포에 `shared` 워크트리가 없으면 … `chore/<주제>`」 줄에도 여는 자리가 본 클론이라고 적고 1절의 그 줄을 가리킨다
- 🟢 한 장 3절 1번의 「워크트리 세션은 브랜치를 지우지 못한다」를 「끝난 작업의 브랜치는 지휘가 치운다(9절). 워크트리 세션은 지우지 않는다」로 고친다. 검증 세션이 phase 브랜치를 지우는 것과 어긋나지 않게 하려는 것이다
- 🟢 `implement.md` 「병렬 갈래」에서 합친 뒤 「phase worktree를 지운다」고 한 줄: 조건과 브랜치 지우기는 한 장 「치우는 법」을 따른다고 한 마디를 잇는다
- 🟢 `tracks.md` 틀의 이름 규칙 줄: 나머지 규칙은 하네스 플러그인의 `docs/worktrees.md` 「종류와 이름」에 있다고 한 마디를 잇는다

- 그 밖의 줄은 고치지 않는다. 줄 번호가 안 맞으면 글자로 찾는다. 못 찾으면 고치지 않고 알린다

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
