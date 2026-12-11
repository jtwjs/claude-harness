# Step 1: audit-path-script

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/rdl-2026-12-11/{PRD,ARCHITECTURE,ADR}.md`(ADR-056 D2 · D4, ARCHITECTURE 「불변 규칙」 · 「코드 지도」)
- 따라야 할 기존 패턴: `plugins/claude-harness/skills/explain/scripts/learn_path.py`(`_second_brain` · `_under` · `_first_free` · `_say` · stdout에는 경로만, 이유는 stderr)
- 테스트(검증 세션이 먼저 커밋한다, 고치지 않는다): `hooks/tests/ledger-audit-path.sh`

## 의도

- 채우는 수용 조건: AC-1 — 결과 파일 경로를 세션이 짓지 않고 스크립트가 내고, 대상 레포 안 · 세컨드브레인 안을 장치로 막는다

## 작업

- 새 파일 `plugins/claude-harness/skills/ledger-audit/scripts/audit_path.py`(실행 권한, `#!/usr/bin/env python3`)
- 사용법: `audit_path.py <대상 레포> [<저장 폴더>]`
  - 인자 수가 1~2가 아니거나 `<대상 레포>`가 폴더가 아니면 이유를 stderr, 종료 2
  - 저장 폴더가 없으면 기본 폴더 `~/.local/share/claude-harness/ledger-audit`(HOME 기준)
  - 두 경로를 `expanduser` 뒤 실제 경로로 푼다(링크를 푼다)
  - 저장 폴더가 대상 레포 안(레포 자신 포함)이면 이유 한 줄을 stderr, 종료 1. 폴더를 만들지 않는다
  - 저장 폴더가 세컨드브레인 안이면 이유 한 줄을 stderr, 종료 1. 폴더를 만들지 않는다. 세컨드브레인은 `learn_path._second_brain()`(지휘 설정 `CLAUDE_CONDUCTOR_CONFIG` 또는 `~/.claude/conductor.json`의 `secondBrain.path`)으로 읽는다
  - 「안」 판정은 글자 앞부분 비교가 아니라 `learn_path._under()`로 한다. 대상 레포 이름으로 시작하는 옆 폴더(`app` 옆 `app-notes`)는 안이 아니다
  - 두 검사를 다 지나면 저장 폴더를 만들고(`parents=True, exist_ok=True`, 못 만들면 stderr · 종료 1), `learn_path._first_free(폴더, "<YYYY-MM-DD>-<대상 레포 폴더 이름>", ".md")` 경로를 stdout에 한 줄 쓰고 종료 0. 파일은 만들지 않는다
- `learn_path.py`는 `sys.path`에 `Path(__file__).resolve().parents[2] / "explain" / "scripts"`를 넣어 불러온다. `learn_path.py`는 고치지 않는다
- 비밀값 · 개인 경로를 출력하지 않는다(경로 한 줄 · 이유 한 줄뿐)

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다. 이 step 판정 대상은 `hooks/tests/ledger-audit-path.sh`(AC-1)다
- `verify.typecheck` · `verify.build`: 이 레포 `harness.json`에 없다
- 엣지 5축:
  - 빈 값·경계: `la-path-sibling-prefix-ok`(대상 레포 이름으로 시작하는 옆 폴더는 경로 한 줄)
  - 비정상 입력: 해당 없음: 인자 오류는 사용법 종료 2뿐이고 잃는 것이 없다(「필요한 테스트」 기준 밖)
  - 실패 경로: `la-path-inside-repo-refused`(대상 레포 안 → 종료 1 · 경로 없음 · 대상 레포에 새 파일 · 폴더 없음)
  - 상태 전이: 해당 없음: 상태가 없다
  - 동시성: 해당 없음: 동시에 도는 것이 없다
  - 중복(덮어쓰기): `la-path-existing-gets-suffix`(같은 이름 파일이 있으면 `-2` 경로, 있던 파일 그대로)
  - 권한 · 비밀(세컨드브레인): `la-path-second-brain-refused`(세컨드브레인 안 → 종료 1 · 세컨드브레인에 새 파일 · 폴더 없음)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/rdl-2026-12-11/ARCHITECTURE.md` 「불변 규칙」(경로는 스크립트만 낸다 · 거절이면 폴더도 안 만든다 · 덮지 않는다) · 「경계 · 의존 방향」(스킬 → 스크립트 → `learn_path.py`, 개발 쪽 파일을 불러오지 않는다).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/rdl/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지. `learn_path.py`를 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 플러그인 스크립트는 하네스 레포 개발 쪽 파일(`hooks/` · `scripts/`)을 불러오지 않는다.
