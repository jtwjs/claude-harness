# Step 2: old-places-conductor

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/wkt-2026-12-24/PRD.md: 「무엇을」 · 「수용 조건」의 AC-21
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-8 · R-9 · 「코드 지도」의 `tracks.md` · `dispatch.md` · `session-end.md` · `seat.md` · `decisions.md` 행 · 「상세 설계」의 「옛 자리 표」 · 「워크트리의 종류를 가리는 법」
- plugins/claude-harness/docs/worktrees.md (통째로. step 1이 쓴 한 장. 옛 자리가 이 글을 가리킨다)
- plugins/claude-harness/templates/.claude/references/tracks.md (통째로)
- plugins/claude-harness/skills/conductor/references/dispatch.md (통째로)
- plugins/claude-harness/skills/conductor/references/session-end.md (통째로)
- plugins/claude-harness/skills/conductor/references/seat.md (통째로)
- plugins/claude-harness/skills/conductor/references/decisions.md (통째로)

## 의도

- 채우는 수용 조건: AC-21. 지휘 쪽 옛 자리를 「옛 자리 표」의 「어떻게」 칸대로 고친다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072). 수용 조건은 검증 세션이 장면으로 돌려 확인한다

## 작업

- 「옛 자리 표」에서 `tracks.md` · `dispatch.md` · `session-end.md` · `seat.md` 행 가운데 「(셋째 PR)」 · 「(둘째 PR)」이 붙지 않은 행을 모두 한다. 「남김」은 손대지 않는다. 「가리킴」은 그 자리의 같은 말을 지우고 한 장(`${CLAUDE_PLUGIN_ROOT}/docs/worktrees.md`. `tracks.md` 틀에서는 「하네스 플러그인의 `docs/worktrees.md`」)의 절 이름을 가리키는 한 줄로 바꾼다. 「고침」은 표에 적힌 새 말로 바꾼다
- `tracks.md` 틀
  - 9줄: 「역할(표의 한 행) 하나 = worktree 하나. 작업(PR) 하나 = `feature/<트랙>-<주제>` 브랜치 하나」로 고친다. 뒤의 두 문장(소유 경로 · 트랙은 소유 규칙)은 남긴다. 주제는 `tmp`로 시작하지 않는다는 것과 역할 이름이 다른 역할 이름에 `-`를 붙인 것으로 시작하지 않는다는 것을 한 줄로 더한다
  - 20 ~ 22줄의 이름 칸과 「위 표」 칸(지휘가 정함, 2026-12-24): 기능 묶음은 새 행이 아니라 역할의 작업이다. 세션 이름(`<레포>-<역할>-<기능>`)은 그대로 두고, 그 역할의 행과 역할 워크트리를 쓴다(역할 워크트리가 쓰이는 중이고 고칠 곳이 안 겹치면 임시 워크트리). 기능 묶음 · 검증 행의 「위 표」 칸을 「그 역할의 행을 같이 쓴다」로 고친다. 상주 행의 이름 칸은 `<레포>-<역할>`로 맞춘다. 「층 역할」이라고 좁혀 적지 않는다
  - 트랙 표(7 ~ 13줄) 아래 역할을 정하는 자리에 두 줄을 더한다: 「행은 역할에만 둔다. 역할은 층(`fe` · `be`) · 앱 · 도메인(결제 · 회원처럼 fe와 be를 같이 맡는 것) 가운데 무엇으로든 나눌 수 있다」 · 「한 기능이 fe와 be를 늘 같이 고치는 레포는 도메인으로 나누는 편이 나란히 일하기 쉽다」. 26줄의 「층마다 검증 · 구현을 따로 둔다」 같은 줄이 새 말과 어긋나면 「역할마다」로 맞추고, 무엇을 맞췄는지 끝 메시지에 적는다
  - 21 · 22줄: 「언제 닫나」 칸을 「「작업의 끝」(`conductor` §7)에 세션만 닫는다. 역할 워크트리는 남긴다(지휘가 닫는다)」로 고친다
  - 24줄: 1회용 세션 행은 남기고, 그 아래에 역할의 임시 워크트리 행(이름 `<레포>-<역할>-tmp-<작업>` · 머지되면 지휘가 지운다)을 더한다. 읽기만 하는 리뷰 세션은 워크트리를 만들지 않는다고 적는다
  - 28 ~ 31줄 공유 구역 표: 표는 남기고, 표 위에 「훅이 보는 목록은 `.claude/harness.json`의 `worktree.sharedPaths`다. 이 표와 같게 둔다. 고치는 곳은 한 장의 `shared` 절」 한 줄을 둔다
  - 34줄: 「공유 파일 목록에 마이그레이션 경로가 있으면 `shared`에서 고쳐 먼저 합친다. 목록에 없거나 `shared` 워크트리가 없으면 그 테이블을 쓰는 트랙 PR에 같이 넣는다. 버전은 타임스탬프라 트랙끼리 겹치지 않는다」
  - 39 ~ 43줄: 한 장을 가리키는 줄로 바꾼다. 「「작업의 끝」대로 지운다」는 지운다. 절 제목(`## 1. worktree 만들고 지우기`)과 `isolation` 옵션 문장은 남긴다
  - 49줄 · 62 ~ 66줄 · 94줄: 표대로(남김 · 가리킴 · 남김). 62 ~ 66은 절 제목을 남기고 본문을 한 장의 `shared` 절을 가리키는 줄로 바꾼다. 다른 글이 「공유 구역 PR(§4)」로 이 절을 부르기 때문이다
- `dispatch.md`: 21 · 75 ~ 79는 남기고 한 장을 가리키는 줄을 더한다. 83 · 116은 표대로 고친다. 116의 명령 줄(`git worktree add …`)은 이 PR에서 그대로 두고 폴더 이름만 `<레포>-<역할>`로 맞춘다(R-9). 151은 손대지 않는다(셋째 PR)
- `session-end.md` 17 ~ 28: 3번의 제목을 「세션을 닫고, phase 워크트리와 임시 워크트리를 지운다」로 고친다. 역할 워크트리는 세션만 닫고 남긴다. 작업이 머지된 역할 워크트리는 기준 브랜치의 끝에 브랜치 없이 두고(`git -C <작업 폴더> switch --detach origin/<기준 브랜치>`) 끝난 로컬 브랜치를 지운다. 지우기 전에 보는 셋과 두 명령은 남긴다. 지우는 조건은 한 장의 「치우는 법」을 가리킨다. 9줄의 「작업 폴더(worktree)와 검증 세션은 남긴다」와 68줄은 뜻이 그대로면 손대지 않는다
- `seat.md` 30: `tracks.md` 21 ~ 22와 같은 말로 고친다. 35: `tracks.md` 24와 같게 고친다. 37은 남긴다
- `decisions.md`: 규칙 파일(`.claude/rules/**` · `CLAUDE.md`)을 고친 PR이 머지되면, 지휘가 돌고 있는 트랙마다 「기준 브랜치를 받으라」고 알린다는 줄 하나를 더한다. 자리는 머지 뒤에 지휘가 하는 일을 적은 절이다. 그런 절이 없으면 더하지 않고 검증 세션에 자리를 묻는다
- 고친 뒤 `grep -rn 'worktree와 같이' plugins/claude-harness/` 로 「세션을 worktree와 같이 닫는다」가 남았는지 본다. 남았으면 그 줄과 파일을 끝 메시지에 적는다(이 step의 파일이면 고친다)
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
- 이 step에서 같이 고치는 두 줄(step 1 · 3 뒤에 찾은 것)
  - `plugins/claude-harness/docs/worktrees.md` 1절 표 아래에 한 줄을 더한다: `harness-init`이 업그레이드 때 잠깐 여는 폴더는 이 종류에 들지 않는다. 트랙 표와 이름 규칙을 걸지 않고, 그 스킬이 끝낼 때 지운다. 1절 「역할을 적는 자리」에도 위 트랙 표의 두 줄(역할을 나누는 법 · 기능 묶음은 역할의 작업)을 같은 뜻으로 적는다
  - `plugins/claude-harness/skills/sdd/references/implement.md` 「닫기」 줄: 「phase 워크트리와 임시 워크트리만 지운다」를 「남은 phase 워크트리와 임시 워크트리만 지운다」로 고친다(phase 워크트리는 합친 뒤 검증 세션이 지우고, 지휘는 남은 것을 지운다)

