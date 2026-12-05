# Step 3: init-doctor-step-test

## 읽어야 할 파일

- CLAUDE.md, docs/flow-2026-12-05/{PRD,ADR}.md (ADR-037 결정 4)
- `plugins/claude-harness/skills/harness-init/SKILL.md` (116줄 근처 `$step.test` 제안 줄)
- `plugins/claude-harness/skills/harness-doctor/SKILL.md` (§1 verify drift)
- `plugins/claude-harness/skills/sdd/scripts/tests_pass.py` 머리 주석(`$step.test` 고르기 규칙, 읽기만)

## 의도

- 채우는 수용 조건: AC-4 — `$step.test` 빈칸을 설치 · 점검에서 잡는다

## 작업

1. `harness-init/SKILL.md`: 「테스트가 오래 걸리면 앱별 `$step.test`를 제안한다」를 「늘 제안한다」로 바꾼다. 제안한 명령은 그 레포(앱별이면 그 폴더)에서 한 번 돌려 통과한 것만 적는다. 비우면 이유 한 줄을 마지막 「비어 있는 칸」 보고에 남긴다(예: 고르는 명령이 없는 스택). 마지막 「비어 있는 칸」 목록에 `verify.$step.test 없음`을 더한다
2. `harness-doctor/SKILL.md` §1에 한 항목을 더한다: `verify.test`가 있는데 `verify."$step".test`가 비면 ⚠️ — step 판정마다 전체 테스트를 돈다. 앱별이면 앱마다 본다. 고칠 길은 `harness-init`의 제안 줄을 가리킨다. 명령은 실행하지 않는다(읽기 전용)
3. 두 스킬에 범위 · 보고 형식 · 재시도 상한 · 애매할 때 기본값 중 빠진 것이 있으면 지금 본문이 하는 일에서 뽑아 한 줄씩 더한다(새 규칙을 지어내지 않는다)
- `tests_pass.py` · `tests_unchanged.py` 코드는 고치지 않는다(ADR-037 결정 4)
- 글 규칙: 평이한 문장. 새로 쓰는 줄에 대문자 경고 · 굵은 글씨 · 🔴 강조를 더하지 않는다

## Acceptance Criteria

- 검증 세션이 판정한다. 구현 세션은 아래 명령을 돌리지 않는다
- `verify."$step".test` 통과
- grep: `harness-init`에 「오래 걸리면」 제안 줄이 0건이고 늘 제안 줄이 있다. `harness-doctor` §1에 `$step` 빈칸 ⚠️ 줄이 있다
- `tdd: false` 사유: 스킬 글만 바뀐다

## 검증 절차

1. 구현 세션은 테스트 · 판정 스크립트를 돌리지 않는다. 구현을 커밋하고 끝 메시지(커밋 sha 한 줄)를 검증 세션에 보낸다
2. 검증 세션이 판정 스크립트 둘과 위 grep을 돌리고 `phases/flow/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다
- 공개 레포다. 사람 이름 · 개인 경로를 쓰지 않는다
