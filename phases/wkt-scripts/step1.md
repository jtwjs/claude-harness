# Step 1: worktree-files-script

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/wkt-2026-12-24/PRD.md: 「무엇을」 · 「결정」의 「환경 파일」 설명 · 「수용 조건」의 AC-13 ~ AC-18 · AC-40 · AC-41 · AC-51 · AC-52 · AC-56
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-5 · R-6 · 「경계와 의존 방향」 · 「코드 지도」의 `scripts/worktree_files.py` 행 · 「상세 설계」의 「환경 파일 스크립트」 · 「워크트리의 종류를 가리는 법」
- docs/plans/wkt-2026-12-24/ADR.md: ADR-116 「결정할 것」의 4행
- plugins/claude-harness/scripts/ 의 파이썬 파일 하나(인자 읽기 · 종료 코드 · 머리 글의 꼴. 예: `local_verify.py`)
- plugins/claude-harness/hooks/lib/worktree_session.py(종류를 가리는 함수. 불러 쓴다)

## 의도

- 채우는 수용 조건: AC-13 · 14 · 15 · 16 · 17 · 18 · 40 · 41 · 51 · 52 · 56. 워크트리를 만들 때 환경 파일을 복사하고, 새 작업을 시작할 때 견준다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072). 수용 조건은 검증 세션이 장면으로 돌려 확인한다

## 작업

- 새 파일 `plugins/claude-harness/scripts/worktree_files.py` 하나. 이 폴더의 있는 파일은 고치지 않는다. 고쳐야 하면 파일과 이유를 검증 세션에 먼저 알리고 멈춘다
- 하위 명령: `new <폴더> <새 브랜치> [<기준>]` · `copy [<폴더>]` · `check [<폴더>]`. 동작은 ARCHITECTURE 「환경 파일 스크립트」의 줄 그대로다(목록 · 복사하지 않고 알리는 것 · 원본 · 이름은 부르는 쪽이 짓는다 · 견주기 · 복사)
- 종료 코드: `check`는 「다름」이나 「없음」이 있으면 0이 아니다. `new`는 워크트리를 만들었는데 복사가 실패하면 워크트리를 남기고 0이 아닌 코드로 끝난다
- 🔴 환경 파일의 값 · 변수 이름 · 해시는 표준 출력 · 표준 오류 · 예외 글 어디에도 내지 않는다(R-5). 내는 것은 파일 이름 · 같음 / 다름 / 없음 · 못 복사한 까닭의 종류 · 무늬 줄 · 원본 알림뿐이다. 파일을 읽다 난 예외의 글을 그대로 내보내지 않는다
- 있는 파일은 덮어쓰지 않는다. 링크는 따라가지 않고 복사하지 않는다(`is_symlink()`로 본다). 레포 밖을 가리키는 줄은 복사하지 않는다
- 「무늬에 맞으면서 git이 무시하는 파일」은 git에 묻는다(`git ls-files --others --ignored --exclude-from=<.worktreeinclude>` 와 `git check-ignore`를 쓰는 식. 무늬를 손으로 풀지 않는다)
- git을 부를 때 경로 목록은 `-z`로 받아 `\0`으로 나눈다
- 표준 라이브러리와 git만 쓴다. 워크트리 종류와 `shared`를 가리는 규칙은 이 스크립트에 다시 짜지 않고 `hooks/lib/worktree_session.py`의 함수를 불러 쓴다. 불러오는 법은 `skills/conductor/scripts/tracks_status.py` 머리의 `sys.path.insert(… "hooks" / "lib")`를 따른다. 불러 쓰면 깨지는 것이 있으면 구현하지 않고 검증 세션에 알린다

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
