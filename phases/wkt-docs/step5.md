# Step 5: old-places-followups

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/wkt-2026-12-24/PRD.md: 「무엇을」 · 「수용 조건」의 AC-21
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-8 · R-9 · 「상세 설계」의 「워크트리의 종류를 가리는 법」(트랙 표의 행은 역할에만 둔다는 줄)
- plugins/claude-harness/docs/worktrees.md (통째로)
- plugins/claude-harness/skills/conductor/references/dispatch.md (통째로)
- plugins/claude-harness/skills/conductor/references/seat.md (통째로)
- git show 14c20bfe:plugins/claude-harness/templates/.claude/references/tracks.md 의 「4. 공유 구역 PR」 절(옮기기 전의 글)

## 의도

- 채우는 수용 조건: AC-21. step 2 뒤에 찾은 두 곳을 맞춘다: 「층마다」가 새 말(역할은 층 · 앱 · 도메인으로 나눌 수 있다)과 어긋나는 줄 · 한 장으로 옮기면서 빠진 옛 말
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072)

## 작업

- `dispatch.md`에서 「FE · BE 기능이면 층마다 따로 연다」는 뜻의 줄(step 2 때 140줄)과 `seat.md`에서 같은 뜻의 줄(step 2 때 37줄): 앞에 「역할이 층으로 나뉜 레포면」을 붙인다. `seat.md` 그 줄의 「검증 · 구현은 같은 worktree에서 차례로 돈다」는 글자 그대로 둔다. `decisions.md`와 `tracks.md` 「계약 먼저 PR」의 「층마다」는 층으로 나눴을 때의 절차라 고치지 않는다
- `docs/worktrees.md` 5절: 옮기기 전 `tracks.md` 「공유 구역 PR」에 있던 말 가운데 빠진 둘을 넣는다
  - 1번 단계에 브랜치 이름 `chore/<주제>`를 적는다
  - 한 줄을 더한다: 「레포에 `shared` 워크트리가 없으면, 공유 파일 변경만 담은 브랜치(`chore/<주제>`)를 기준 브랜치에서 따 작게 올리고 먼저 머지한다. 각 트랙이 받아 가는 것은 같다」
- 이 세 파일에서 그 밖의 줄은 고치지 않는다
- 「옛 자리 표」의 줄 번호는 작업을 시작한 때의 것이다. 줄 번호가 안 맞으면 글자로 그 줄을 찾는다. 못 찾으면 고치지 않고 검증 세션에 알린다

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
