# Step 7: doctor-ops-owner

`tdd: false` — 사유: 이 레포에는 테스트가 없다(ADR-072). 고칠 시험 파일도 없다.

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/ops-log-2026-12-24/PRD.md: 「무엇을」 · 「상황별 동작」의 「점검 · `ops.owner`가 `other`」 행 · 「수용 조건」의 AC-10
- plugins/claude-harness/skills/harness-doctor/SKILL.md (고칠 파일. Read 도구로 통째로 읽는다)

## 의도

- 채우는 수용 조건: AC-10(점검 몫) — 다른 사람이 맡아 운영 장부를 안 깐 레포에서 점검이 운영 「장부 없음」을 내지 않는다

## 작업

고칠 파일은 `plugins/claude-harness/skills/harness-doctor/SKILL.md` 하나이고, 「7-a. 스택 팩」의 한 줄만 바꾼다. 새 검사는 더하지 않는다(이번 범위 밖).

- 지금: ``팩과 상관없이(팩 없는 레포 포함) `.claude/rules/operations.md`가 없으면 ⚠️ 「장부 없음」(운영).``
- 새 글자: ``팩과 상관없이(팩 없는 레포 포함) `.claude/rules/operations.md`가 없으면 ⚠️ 「장부 없음」(운영). `.claude/harness.json`의 `ops.owner`가 `other`면 내지 않는다. 배포와 서버를 다른 사람이 맡아 운영 장부를 안 깐 레포다(하네스 레포 ADR-120).``

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`는 비어 있다: 이 레포에는 테스트가 없다)
- `grep -cF '`ops.owner`가 `other`면 내지 않는다' plugins/claude-harness/skills/harness-doctor/SKILL.md`가 1이다
- `git diff --numstat`의 이 파일 줄이 `1	1`이다

## 검증 절차

1. 검증 세션이 위 AC 명령과 판정 스크립트 둘을 돌린다.
2. 결과는 검증 세션이 `phases/ops-owner-questions/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치본의 `harness-doctor` 글은 고치지 않는다.
- 점검 스킬에 새 검사나 새 절을 더하지 않는다.
