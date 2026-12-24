# Step 2: tracks-status

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/wkt-2026-12-24/PRD.md: 「무엇을」 · 「수용 조건」의 AC-20 · AC-31 · AC-39 · AC-42 · AC-52
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-5 · 「경계와 의존 방향」 · 「코드 지도」의 `tracks_status.py` · `progress.md` · `dispatch.md` 행 · 「상세 설계」의 「현황 스크립트(`tracks_status.py`)」 · 「워크트리의 종류를 가리는 법」 · 「옛 자리 표」의 `progress.md` 31 · `dispatch.md` 151 · `tracks_status.py` 4~5 행
- plugins/claude-harness/skills/conductor/scripts/tracks_status.py (통째로)
- plugins/claude-harness/skills/conductor/references/progress.md (통째로)
- plugins/claude-harness/skills/conductor/references/dispatch.md (통째로)
- plugins/claude-harness/scripts/worktree_files.py(`check`를 부르는 법)

## 의도

- 채우는 수용 조건: AC-20 · 31 · 39 · 42 · 52. 현황 표에 뒤처짐 칸과 환경 파일 칸을 더하고, 지울 목록을 phase 워크트리만으로 좁힌다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072). 수용 조건은 검증 세션이 장면으로 돌려 확인한다

## 작업

- `tracks_status.py`: ARCHITECTURE 「현황 스크립트」의 다섯 줄 그대로다
  - 뒤처짐 칸: 기준 브랜치보다 몇 커밋 뒤인지. 못 세면 `?`
  - 환경 파일 칸: 워크트리마다 `worktree_files.py`의 `check`를 불러 같음 · 다름 · 없음을 낸다. 판정을 다시 짜지 않는다. 부를 수 없으면 `?`
  - 지울 목록: phase 워크트리만. 조건 셋(부모 워크트리의 `phases/<phase>/index.json`에 남은 step 없음 · phase 브랜치의 끝이 부모 브랜치에 듦 · 안 올린 변경 없음). 부모나 상태 파일을 못 찾으면 내지 않는다
  - 임시 워크트리는 「임시」로만 표시한다. 역할 워크트리는 지울 목록에 내지 않는다
  - 트랙 매칭: 브랜치 이름에 더해 폴더 이름(`<레포>-<역할>`)도 본다
  - 머리 글(4 ~ 5줄)을 코드와 같이 고친다
- `progress.md` 31 · `dispatch.md` 151: 「옛 자리 표」대로 고친다(폴더 이름도 본다 · 지울 목록은 phase 워크트리만 · 임시 워크트리는 「임시」)
- 현황의 결과 꼴(칸 이름 · 줄 수)이 바뀐다. 그 결과를 옮겨 적는 글을 `grep -rn '지울 worktree' plugins/claude-harness/` 로 찾아, 칸이나 줄을 따로 적은 곳이 있으면 같이 고친다. 찾은 곳과 고친 곳을 끝 메시지에 적는다
- 「0개」와 「못 셈」을 가른다. 못 센 것을 0으로 내지 않는다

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
