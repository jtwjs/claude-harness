# Step 5: real-run

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/pr-body-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-3, AC-4, AC-5, AC-8, AC-11, AC-14
- docs/plans/pr-body-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-1 · 「요청 하나 따라가기」
- plugins/claude-harness/skills/pr-write/references/body-template.md · plugins/claude-harness/templates/.github/PULL_REQUEST_TEMPLATE.md (앞 step들이 고친 새 틀)

## 의도

- 채우는 수용 조건: AC-3, AC-4, AC-5, AC-6, AC-8, AC-11, AC-14 — 고친 틀로 쓴 글을 고치지 않은 머지 가드와 규칙 후보 스크립트에 실제로 넣어 본다

## 작업

`kind: "measure"`, tdd: false — 사유: 바꿀 파일이 없는 실제 환경 step이다. 검증 세션이 돈다. 구현 세션에 넘기지 않는다.

임시 폴더의 스크립트에서 `plugins/claude-harness/hooks/lib/pr_merge_ok.py`의 `human_left` · `RISK` · `FENCE`와 `plugins/claude-harness/skills/conductor/scripts/merge_checks.py`의 `_rules`를 불러 아래 글을 넣는다. 글은 고친 `body-template.md`의 코드 블록에서 뽑아 만든다. 스크립트는 레포에 남기지 않는다. 실행한 명령과 출력을 `summary`에 적는다.

1. 새 틀로 쓴 글 셋(AC-3)
   - 볼 것이 없음(「없음」 한 줄) → 남은 항목 0 · Risk Score 하나
   - 볼 것이 남음(체크 줄 둘 가운데 하나만 체크) → 남은 항목 1
   - 채우지 않은 틀(코드 블록에서 뽑은 그대로) → 남은 항목 1 이상이고 Risk Score 머리 줄을 못 찾음
2. 「없음」 아래에 안 고친 리뷰 지적 맨 글 두 줄(AC-11) → 남은 항목 0
3. 접힌 회고 안의 규칙 후보(AC-4): 목록 줄 둘과 `### 규칙 후보` 제목 아래 한 줄 → 접지 않은 같은 글과 같은 세 줄
4. 바뀐 규칙 줄을 코드 블록에 넣어 「변경 사항」 뒤에서 접은 글(AC-14). 바뀐 줄 안에 체크 줄 · 「사람이 볼 것」 제목 · Risk Score 머리 줄 · 「규칙 후보」 글자를 넣는다 → 남은 항목 수 · Risk Score · 규칙 후보 줄이 그 절이 없는 같은 글과 같다
5. 채우지 않은 깔아 주는 틀(AC-5) → 남은 항목 0 · Risk Score 머리 줄 없음(고치기 전과 같다)
6. 고친 깔아 주는 틀을 채우고, 고친 `pr-write` 글의 5단계대로 틀에 없는 칸(전 → 후 · 바뀌지 않은 것 · 위험 · Risk Score 표)을 더한 PR 글 하나(AC-5 · AC-6). 볼 것 줄 둘 가운데 하나만 체크한다 → `## 확인 기록` 제목이 하나이고 남은 항목이 1이다. Risk Score 머리 줄이 하나다. 접힌 「검증」이 있고 「모델이 검증한 것」이 따로 더해지지 않았다
7. `bash scripts/syntax-check.sh`(AC-8) → 종료 0
8. `git diff --name-only origin/main...HEAD -- plugins/claude-harness/hooks plugins/claude-harness/skills/conductor/scripts`가 비어 있다(R-1)

AC-9(이 PR 글의 시작 지점과 글자 수)와 AC-10(GitHub 화면에서 접은 절 열기)은 PR을 만든 뒤에만 볼 수 있다. 이 step이 아니라 마무리에서 검증 세션이 보고 PR 본문에 적는다.

## Acceptance Criteria

- 위 1~8의 출력이 적힌 기대와 같다. 다르면 실패를 찾은 것이다. 수정 step을 만든다
- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과

## 검증 절차

1. 검증 세션이 위 명령을 실행하고 출력을 `summary`에 적는다.
2. 결과는 검증 세션이 `phases/pr-body/index.json`의 해당 step에 적는다:
   - 성공 → `status:"completed"` + `summary`(실행한 명령과 결과)
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 금지: 가드가 놓치는 길을 새로 찾으면 `summary` · PR · 커밋에는 개수만 적고 내용은 지휘에 메시지로 보낸다
