# Step 3: spec-phase-gaps

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/sdd/references/implement.md: 「병렬 갈래 (나눔 모드)」 · 「구현 세션 열기 (나눔 모드)」
- plugins/claude-harness/skills/sdd/references/plan.md: 「2. 범위」 · `after` 설명

## 의도

- step 2에서 구현 세션이 짚은 「읽는 세션이 추측할 자리」 다섯을 글 시험 앞에 메운다. 설계는 그대로다(설계서 「10. 상세 설계」의 세 단계 줄)
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072)

## 작업

- `plan.md` 「phase를 셋으로 나눈다: 스펙 → FE · BE(나란히) → 붙임」: 「세 단계(phase 넷)로 나눈다: 스펙 → FE · BE(나란히) → 붙임」으로. 「위 세 phase로 나눴으면」 · `after` 설명의 「§2의 세 phase」도 「세 단계」로 맞춘다. `design.md` Readiness 줄과 `seat.md`가 「세 phase」라고 적었으면 같이 맞춘다
- `plan.md` 표 아래 「그 계약을 쓰는 다른 트랙이 있으면 스펙 phase 대신 「계약 먼저」 차례를 따른다」 뒤에 잇는다: 그때는 스펙 phase를 두지 않는다. 계약 PR이 머지된 뒤 기준 브랜치에서 새 브랜치를 열고, FE · BE phase를 `after` 없이 나란히 시작한다. 붙임 phase는 그대로 둔다
- `plan.md` `after` 설명의 앞 예시 「한 세션이 FE · BE를 다 맡으면 동작 단위 세로 조각」: 「동작 단위로 나눴으면 세로 조각」으로. 조건이 새 예시와 겹치지 않게 하려는 것이다
- `implement.md` 「병렬 갈래」 머리 문단의 「선행이 트랙 브랜치에 합쳐져 지금 시작할 수 있는 phase」: 「선행이 트랙 브랜치에 들어와(phase worktree에서 합쳐졌거나 트랙 worktree에서 바로 끝났다) 지금 시작할 수 있는 phase」로. `plan.md`의 같은 말(「선행이 합쳐져 지금 시작할 수 있는 phase끼리는」)은 「선행이 트랙 브랜치에 들어와」로 맞춘다
- `implement.md` 「병렬 갈래」 2번 앞이나 안에 한 줄: 혼자 돈 phase(예: 스펙 phase)를 트랙 worktree의 구현 세션이 맡았으면, 동시에 도는 phase의 worktree를 만들기 전에 그 구현 세션을 닫는다. 동시에 여는 구현 세션은 닫은 것을 빼고 센다
- `implement.md` 「병렬 갈래」 8번에 step 2가 더한 문장 뒤에 한 마디: 그 phase는 트랙 worktree에서 구현 세션을 새로 열어 돈다

고치지 않는 것

- 이 목록 밖의 줄. 고치다 다른 곳이 걸리면 넓히지 않고 끝 메시지에 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포에는 타입 검사 · 빌드 명령이 없다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조: `docs/plans/wkt-2026-12-24/ARCHITECTURE.md`의 「경계와 의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wkt-session/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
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
