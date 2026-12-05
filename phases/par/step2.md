# Step 2: sdd-parallel-branch

## 읽어야 할 파일

- CLAUDE.md, docs/par-2026-12-06/{PRD,ARCHITECTURE,ADR}.md (ADR-038 결정 1 · 2 · 4~8), docs/par-2026-12-06/DESIGN-DOC.md 「9. 열린 질문」 아래 「예」 단락과 「8. 상황별 동작」
- `plugins/claude-harness/skills/sdd/SKILL.md` — 「세션 모드 — 나눔 / 하나」(:30-41) · 「구현 세션 열기」(:64-) · 「② IMPLEMENT」
- `plugins/claude-harness/skills/sdd-plan/SKILL.md` — §2 phase 나눔(:26) · §3 범위 최소화 · phase는 끝까지(:32-33) · `after`(:78)
- `plugins/claude-harness/skills/sdd/references/design.md` — Readiness 8(:170)
- `plugins/claude-harness/templates/.claude/references/track-brief.md` — 「끝나면 지휘에 보고」 판정 재료 칸

## 의도

- 채우는 수용 조건: AC-1 · AC-4 · AC-5 — 병렬 갈래를 sdd에, 파일 목록 · 크기 기준 · FE · BE 관계를 계획에, 숫자 세 줄을 보고 틀에 적는다

## 작업

- `sdd/SKILL.md`: 나눔 모드 절에 병렬 갈래 하나를 더한다. 담을 것: 언제(`after` 없는 phase 둘 이상, 한 검증 세션이 동시에 여는 구현 세션 상한은 ADR-038 결정 7을 가리킨다 — 값을 옮겨 적지 않는다) · phase마다 worktree · 브랜치(`feature/<트랙>-<phase>`, 트랙 브랜치에서) · phase 안은 지금 순서 그대로, 판정은 그 phase worktree에서 · 상태 파일은 트랙 worktree에서만 · phase 끝나면 트랙 브랜치로 합치고 구현 세션을 닫고 worktree를 지운다 · 합칠 때 충돌이면 풀지 않고 멈춰 지휘에 보고(재시도 0회) · `after` 있는 phase는 선행이 합쳐진 뒤 · 그 밖은 지금처럼 같은 worktree. 「같은 worktree · 같은 브랜치」 문장(:37)은 「동시에 도는 phase가 없을 때」로 좁힌다. 근거는 「하네스 레포 ADR-038(…)」로 단다
- `sdd/SKILL.md` 「구현 세션 열기」: 이름에 `-impl2`를 더하고(ADR-038 결정 8), 폴더 값은 그 phase worktree라고 적는다. 「닫기」에 phase가 합쳐지면 닫는다를 더한다
- `sdd/SKILL.md`: 설계서 「9. 열린 질문」 아래 「예」 단락을 한 예로 옮긴다(트랙 이름은 `<트랙>`으로)
- `sdd-plan/SKILL.md`: §2 또는 §3에 phase마다 바꿀 파일 목록을 적는다(동시에 도는 phase끼리 겹치면 `after`로 잇거나 한 phase로) · phase 크기 기준 「구현 세션 하나가 phase 전체를 자동 압축 없이 끝내는 크기」(step 기준은 그대로) · FE · BE를 나눈 세션이면 병렬은 각 층 검증 세션 안에서만(ADR-019 E8 그대로)
- `design.md` Readiness 8: 「몇 개, 어느 세션에」 뒤에 「동시에 도는 phase와 phase별 바꿀 파일」을 더한다
- `track-brief.md` 판정 재료: 동시 구현 세션 수 · 자동 압축 난 구현 세션 수(검증 세션이 대화 기록의 `compact_boundary` · `trigger: auto` 줄로 셈) · 합칠 때 충돌 횟수 줄을 더한다
- 강조어 대신 평이한 문장. 하네스 글에 칸 여는 도구 이름을 쓰지 않는다(ADR-036)

## Acceptance Criteria

- `verify.test` 통과 — 검증 세션이 판정한다(`$step.test`)
- `tdd: false` 이유: 스킬 · 템플릿 글만 바뀐다. 판정은 grep 출력과 사람이 읽기(AC-1 👤)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/par-2026-12-06/ARCHITECTURE.md` 불변 규칙.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/par/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
