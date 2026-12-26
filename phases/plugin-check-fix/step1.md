# Step 1: move-pair-judgement

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-check-fix-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-7
- docs/plans/plugin-check-fix-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-4 · 「코드 지도」의 `tdd-guard.sh` · `tdd_guard.py`
- docs/hook-authoring.md: 첫 파일을 쓰기 전에 읽는다
- plugins/claude-harness/hooks/tdd-guard.sh
- plugins/claude-harness/hooks/shared-commit.sh(껍데기의 본)

## 의도

- 채우는 수용 조건: AC-7. 판정을 두 자리가 같이 쓰려면 먼저 파일로 떼야 한다. 이 step 뒤에도 파일 수정 도구의 결과는 글자까지 같다
- `tdd: false` 이유: 플러그인에는 테스트를 새로 쓰지 않는다(하네스 레포 ADR-072). 확인은 장면 모음과 직접 돌린 출력으로 한다

## 작업

- 검증 세션이 넘기기 전에 `scripts/hook-scenes.py`에 지금 동작을 붙드는 장면을 더해 커밋한다(고치기 전 훅에서 통과): 선언만 있는 파일 · 테스트 파일 · 면제 · 대상 밖 · 레포 밖 · Edit으로 함수를 넣음 · 코틀린 짝 있음과 없음 · 꺼짐 · 설정 없음 · 설정 깨짐
- `plugins/claude-harness/hooks/lib/tdd_guard.py`를 만든다. `tdd-guard.sh`의 파이썬 글을 옮기고 아래 함수로 나눈다
  - `settings(root) -> (state, tdd)`: state는 `on` · `off` · `nocfg` · `badinput`
  - `pair(root, rel, after, tdd, coming=frozenset()) -> (result, detail, expect)`: result는 `ignore` · `paired` · `missing`. `after`가 `None`이면 내용을 모르는 것이라 선언 판정을 건너뛴다. `coming`은 같은 커밋에 들어갈 파일(레포 최상위 기준)이고, 짝 후보가 여기 있어도 `paired`다
  - `edit(payload, root)`: 지금의 `Write|Edit` 길. 결과 이름 · 상세 · 거절 글이 지금과 글자까지 같다
- 출력 계약은 지금과 같다: 막으면 거절 JSON 한 줄, 아니면 `결과<탭>상세` 한 줄, 종료 0
- `tdd-guard.sh`는 `python3 -I <lib>/tdd_guard.py`를 부른다. `-I`는 스크립트 폴더를 찾는 길에서 빼므로, 다른 lib 모듈이 필요하면 그 파일 안에서 자기 폴더를 넣는다
- `edit` 길은 다른 lib 모듈을 import하지 않는다. 셸 해석 모듈이 깨져도 파일 수정 도구의 판정은 살아 있어야 한다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 종료 0
- `python3 scripts/hook-scenes.py` 종료 0. 기존 `tdd-*` · `hks-fake-tdd` 장면의 기대 값은 바뀌지 않는다

## 검증 절차

1. 검증 세션이 위 명령을 실행한다. 구현 세션은 `python3 scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. ARCHITECTURE의 「경계 · 의존 방향」과 「불변 규칙」에 대조한다.
3. 결과는 검증 세션이 `phases/plugin-check-fix/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 의존 방향 위반 · 요청 범위 밖 수정 · `scripts/hook-scenes.py`와 `dotfiles/tests/` 수정 금지. 장면이 틀렸다고 보면 고치지 않고 이유를 검증 세션에 보낸다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정 · 깔린 플러그인 폴더의 훅)를 고치지 않는다. 읽는 것은 스킬이 시키는 플러그인 문서만이다.
- 훅이 놓치는 꼴을 찾으면 코드 주석 · 커밋 · 문서에 내용을 쓰지 않는다. 개수만 쓰고 내용은 검증 세션에 메시지로 보낸다.
- 커밋에 사람 이름 · 개인 컴퓨터의 실제 경로를 넣지 않는다.
