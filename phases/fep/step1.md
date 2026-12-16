# Step 1: entry-command

## 읽어야 할 파일

- CLAUDE.md, docs/fep-2026-12-16/{PRD,ARCHITECTURE,ADR}.md
- `.claude/rules/non-obvious-patterns.md` — 「셸 스크립트의 `$(...)` 안에서는 `case`를 쓰지 않는다」
- `plugins/claude-harness/scripts/base-branch.sh` — 플러그인 셸 스크립트 머리 · 주석 꼴
- `hooks/tests/plugin-entry.sh` — 이 step 테스트(검증 세션이 커밋함, 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 — 버전과 상관없이 같은 글자로 플러그인 폴더를 얻는 명령이 있어야 뒤 step이 글을 바꿀 수 있다

## 작업

- 새 파일 `plugins/claude-harness/bin/claude-harness`(확장자 없음, 실행 권한 `chmod +x`, 첫 줄 `#!/usr/bin/env bash`)
- 계약(ADR-062 결정 1):
  - `claude-harness root` → 표준 출력에 플러그인 폴더(이 파일이 있는 `bin/`의 부모) 절대 경로 한 줄, 끝 `/` 없음, 종료 0
  - 인자 없음 · `root` 아닌 인자 · 인자 둘 이상 → 표준 출력 없음, 표준 오류에 `쓰는 법: claude-harness root` 한 줄, 종료 2
  - 자기 위치는 `${BASH_SOURCE[0]}`에서 시작해 링크를 끝까지 푼 실제 파일로 정한다. `readlink -f`를 쓰지 않고 `readlink`(옵션 없음) 반복으로 푼다. 상대 링크는 링크가 있던 폴더 기준으로 푼다
  - 환경 변수(`CLAUDE_PLUGIN_ROOT` 포함) · 현재 폴더 · `~/.claude` 아래 파일을 읽지 않는다. 파일을 쓰지 않는다
- 머리 주석: 무엇(고정 진입점) · 왜(ADR-062 참조, 값 복사 없이) · 쓰는 법 · 종료 코드. 주석은 레포 셸 스크립트 꼴대로 한국어
- macOS `/bin/bash` 3.2에서 돈다. `$(...)` 안에 `case`를 쓰지 않는다
- `hooks/test-map.tsv`는 검증 세션이 테스트 커밋에서 이미 고쳤다. 손대지 않는다

## Acceptance Criteria

- `bash -n plugins/claude-harness/bin/claude-harness` 종료 0(구현 세션이 돌려도 된다)
- `verify.$step.test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `entry_usage_without_args`
  - 비정상 입력: `entry_usage_on_unknown_arg`
  - 실패 경로: 해당 없음: 명령은 읽기만 하고 실패할 외부 자원이 없다. 플러그인이 꺼진 경우는 셸이 내는 실패라 우리 코드가 돌지 않는다
  - 상태 전이: 해당 없음: 상태가 없다
  - 동시성: 해당 없음: 읽기만 하는 명령
  - 링크 · 현재 폴더(AC-1 · AC-2): `entry_root_from_other_cwd` · `entry_root_via_symlink`

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. `bash -n`은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/fep-2026-12-16/ARCHITECTURE.md` 「불변 규칙」 · 「경계 · 의존 방향」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/fep/index.json`에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- 이 step은 `bin/claude-harness` 한 파일만 만든다. 스킬 글은 step 2다.
