# Step 3: pr-write-call

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/lvc-2026-12-06/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md` (ADR-039 결정 3 · 4와 설계서 「10. 상세 설계」의 `pr-write` 문단이 이 step의 정본이다)
- `plugins/claude-harness/skills/pr-write/SKILL.md` (이 step에서 고친다)
- `plugins/claude-harness/scripts/local_verify.py` 머리 docstring (종료 코드 뜻. 고치지 않는다)

## 의도

- 채우는 수용 조건: 없음(글만 바뀐다). 받치는 것: ADR-039 결정 3 · 4 — `pr-write`가 push 뒤 공용 스크립트를 불러야 설치 레포에 저절로 들어간다
- tdd: false 이유: 스킬 글만 바뀌고 실행할 동작이 없다. 글을 보는 기존 묶음(`@docs`)이 돈다

## 작업

### `plugins/claude-harness/skills/pr-write/SKILL.md`

1. 「2단계: 원격 브랜치 푸시」 다음, 「3단계」 앞에 「## 2.5단계: 로컬 검증 표시」 절을 더한다. 담을 것(평이한 문장, 강조어 없이):
   - 왜: PR CI가 없는 레포는 머지 가드의 「CI 체크 전부 통과」를 못 채운다. 이 단계가 통과한 머리 커밋에 `local-test` 상태를 올려 그 체크를 채운다(하네스 레포 ADR-039)
   - 명령: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/local_verify.py"`
   - 종료 코드마다: 0이면 5단계 「모델이 검증한 것」에 「로컬 검증 통과 → `local-test` 상태」 한 줄 · 3이면 PR CI가 있어 넘어간다 · 1이면 PR은 그대로 만들고, 6단계 결과에 스크립트가 낸 이유 한 줄을 쓴다(머지 때 가드가 묻는다). 재시도하지 않는다
   - 이 머리 커밋에 이미 돌렸으면(같은 세션에서 같은 sha로 종료 0을 봤거나, 레포 글이 PR 전에 돌리라고 한 스크립트를 돌렸으면) 다시 돌리지 않는다
   - PR을 만든 뒤 커밋을 더 push하면 새 머리에는 상태가 없다. 그 커밋을 올린 세션이 같은 명령을 다시 돌린다
2. 「4.6단계」의 「누가 머지하나」 줄에서 「PR CI 통과」 뒤에 한 구절을 더한다: PR CI가 없는 레포는 2.5단계가 올린 `local-test` 상태가 그 체크다
3. 다른 단계 · 다른 줄은 고치지 않는다

## Acceptance Criteria

- `bash hooks/test.sh --since <넘긴 HEAD sha>` 통과(검증 세션이 판정한다. 표 `plugins/claude-harness/skills/**` → `@docs`)
- 검증 세션이 `grep -n "2.5단계: 로컬 검증 표시" plugins/claude-harness/skills/pr-write/SKILL.md` 1줄 · `grep -c "local_verify.py" plugins/claude-harness/skills/pr-write/SKILL.md` 1 이상을 본다
- 엣지 5축: tdd: false라 두지 않는다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트를 돌리지 않는다.
2. 글 규칙 대조 — 강조어 대신 평이한 문장, 범위 · 재시도 상한(0회) · 애매할 때 기본값(PR은 만든다)이 글에 있다.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/lvc/index.json`의 해당 step에 적는다:
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: `conductor` · `harness-init` · 템플릿 글은 고치지 않는다(다른 트랙 소유). 고쳐야 한다고 보면 멈추고 알린다
