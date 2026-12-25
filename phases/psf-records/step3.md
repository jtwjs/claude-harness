# Step 3: hook-log-repo-column

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-tmp-small-fix-2026-12-25/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-8 · AC-9
- docs/plans/plugin-tmp-small-fix-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-7 · R-8 · 「코드 지도」의 `hook-log.sh` · 「상세 설계」의 「기록 셋」 · 「기술 결정」의 훅 기록의 레포 칸
- docs/hook-authoring.md

## 의도

- 채우는 수용 조건: AC-8 · AC-9 — 레포 칸이 비지 않게 하고 홈 폴더의 이름은 남기지 않는다

## 작업

- 바꿀 파일: `plugins/claude-harness/hooks/lib/hook-log.sh`
- `hook_log()`에서 레포 값을 `REPO_ROOT` → `CLAUDE_PROJECT_DIR` → `$PWD` 차례로 정한다. 비어 있는 값은 건너뛴다
- 그 값이 `$HOME`과 같으면 `~`를 적는다. 끝의 `/`는 떼고 견준다. 아니면 마지막 폴더 이름을 적는다. 이름이 비면 `?`를 적는다
- 이름의 탭과 줄바꿈은 공백으로 바꾼다. 칸이 밀리지 않게 하려는 것이다
- 새 프로세스를 띄우지 않는다. macOS의 bash 3.2에서 도는 치환만 쓴다. `set -u`인 훅이 부르므로 없는 변수에 기본값을 둔다
- 훅 파일들의 `REPO_ROOT=…` 줄은 고치지 않는다
- 머리 주석의 「레포」 칸 설명을 고친다: 훅이 정한 레포나 세션을 연 폴더의 이름이고, 홈 폴더는 `~`다
- `$(...)` 안에서 `case`를 쓰지 않는다(.claude/rules/non-obvious-patterns.md)

## Acceptance Criteria

- `.claude/harness.json`의 `verify.typecheck`는 비어 있다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과
- 레포에서 돌리면 폴더 이름, 홈 폴더에서 돌리면 레포를 정하는 훅과 안 정하는 훅 모두 `~`가 찍힌다(검증 세션이 돌린다)
- `tdd: false`인 까닭: 이 레포에는 테스트를 두지 않는다(ADR-072)

## 검증 절차

1. 구현 세션은 `bash scripts/syntax-check.sh`를 돌려도 된다. 그 밖의 확인은 검증 세션이 장면과 직접 돌린 출력으로 한다.
2. ARCHITECTURE.md 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/psf-records/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- `scripts/hook-scenes.py`는 고치지 않는다. 검증 세션이 고친다. 새 테스트 파일도 만들지 않는다(CLAUDE.md 「검증」).
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이름 검사가 못 보는 길을 주석 · 커밋 · 메시지에 풀어 적지 않는다. 레포에는 개수만 적는다.
- 버전 파일을 고치지 않는다.
