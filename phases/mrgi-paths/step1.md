# Step 1: paths-contract

## 읽어야 할 파일

- CLAUDE.md, docs/mrg-2026-12-18/{PRD,ARCHITECTURE,ADR}.md, docs/mrg-2026-12-18/DESIGN-DOC.md 「10. 상세 설계」의 `paths.json` 꼴 · `machine.json` 꼴 · 「읽는 함수」 표
- `plugins/claude-harness/hooks/lib/identifier_check.py` — 같은 폴더의 파이썬 모듈 꼴(모듈 docstring · 표준 라이브러리만 · `main()` CLI)
- `plugins/claude-harness/hooks/lib/conductor.py` — 같은 폴더의 하위 명령 CLI 꼴
- `hooks/tests/paths-contract.sh` — 이 step의 테스트(검증 세션이 커밋한다, 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 — 공개 경로는 `paths.json` 한 곳에서, 이 맥 값은 `machine.json`에서 읽는 함수 하나를 둔다(ADR-071 결정 3). 비공개 목록 자리를 푸는 함수도 여기 둔다(step 3의 훅이 부른다)

## 작업

- 새 파일 `plugins/claude-harness/paths.json` — 꼴은 설계서 「10. 상세 설계」 `paths.json` 꼴 그대로. 이 step은 `kits` 값을 stack-kits 값(`"repoPath": "jtwjs/stack-kits"`, `"tagPrefix": "v"`)으로 둔다
- 새 파일 `plugins/claude-harness/hooks/lib/paths.py` — 함수와 CLI를 같은 이름으로 둔다
  - 계약 파일 자리: 환경 변수 `CLAUDE_HARNESS_PATHS`가 있으면 그 경로, 없으면 이 파일 기준 `../../paths.json`(플러그인 폴더의 `paths.json`)
  - `get(key) -> 값`: 점으로 이은 키(`kits.repoPath`)를 따라간다. CLI `paths.py get <키>`는 글자면 그대로, 객체 · 배열이면 JSON 한 줄을 stdout에 낸다. 종료 0 · 없는 키 1(stderr 한 줄 `paths: 없는 키 <키>`) · 계약 파일을 못 읽거나 JSON이 아니면 2
  - `machine(key) -> 글자`: `~/.config/claude-harness/machine.json`(폴더 · 파일 이름은 계약 `local.dir` · `local.machine`에서 읽는다)의 그 키. 값이 `~` 또는 `~/`로 시작하면 홈으로 편다. 파일이 없거나 JSON이 아니거나 키가 없으면 계약 `machineDefaults`의 값. CLI `paths.py machine <키>` 종료 0 · `machineDefaults`에도 없는 키 1
  - `private_list() -> 경로 또는 None`: 새 자리(`local.dir`/`local.privatePatterns`)에 파일이 있으면 그 경로. 없고 옛 자리(`local.legacyDir`/`local.privatePatterns`)에 있으면 옛 경로를 돌려주고 stderr에 안내 한 줄: `ℹ️ 비공개 목록을 옛 자리(<옛 경로를 ~ 꼴로>)에서 읽었습니다. <새 경로를 ~ 꼴로>로 옮기세요`. 둘 다 없으면 None. CLI `paths.py private-list`는 경로가 있으면 stdout에 한 줄, 없으면 출력 없이. 늘 종료 0
  - 홈은 `HOME` 환경 변수로 푼다(`os.path.expanduser`). 안내 글에는 홈 절대 경로를 쓰지 않고 `~` 꼴로 쓴다
  - 인자가 틀리면 stderr에 쓰는 법 한 줄 · 종료 2
- CRITICAL: 플러그인 스크립트는 개발 쪽 파일(`hooks/` · `scripts/` 루트 폴더)을 불러오지 않는다(레포 `CLAUDE.md` 「구조」). 표준 라이브러리만 쓴다
- CRITICAL: 공개 파일에 사람 이름 · 홈 절대 경로 · 회사 식별자를 쓰지 않는다
- `paths.json`에 설계서 꼴에 없는 키를 더하지 않는다(ARCHITECTURE 「ADR 문턱을 넘지 않은 결정」 첫 줄)

## Acceptance Criteria

- `verify."$step".test` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `paths-machine-missing-default` · `paths-machine-key-missing-default`
  - 비정상 입력: `paths-get-unknown-key-exit1` · `paths-contract-broken-exit2`
  - 실패 경로: `paths-machine-unknown-key-exit1` · `paths-private-list-none`
  - 상태 전이: `paths-machine-file-value-tilde` · `paths-private-list-legacy-notice` · `paths-private-list-new-wins`
  - 동시성: 해당 없음: 읽기만 하고 파일을 쓰지 않는다
- 본 동작: `paths-get-kits-repopath` · `paths-get-real-contract`

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돈다. 구현 세션은 테스트를 돌리지 않는다.
2. 아키텍처 대조 — 새 파일 둘(`paths.json` · `hooks/lib/paths.py`)만 생긴다. 개발 쪽 파일을 불러오지 않는다.
3. 결과는 검증 세션이 `phases/mrgi-paths/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
