# Step 1: unchanged-three-places

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-tmp-small-fix-2026-12-25/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-4 · AC-5
- docs/plans/plugin-tmp-small-fix-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-5 · 「코드 지도」의 `tests_unchanged.py` · 「상세 설계」의 「무변경 판정」 · 「기술 결정」의 무변경 판정의 범위

## 의도

- 채우는 수용 조건: AC-4 · AC-5 — 한 곳에서만 바뀐 테스트도 돌려보낸다

## 작업

- 바꿀 파일: `plugins/claude-harness/skills/sdd/scripts/tests_unchanged.py`
- `main`의 `changed`를 `diff <sha> HEAD` · `diff --cached <sha>` · `diff <sha>` · `ls-files --others`의 합으로 만든다. 셋 다 `--no-renames --name-only -z`를 쓴다. 이미 있는 `git_z`로 부른다
- `TEST_FILE` · `NOT_TEST` · `WATCH` · `only_version_changed`와 종료 코드는 그대로 둔다
- 머리 주석 「보는 범위」를 세 곳을 따로 견준다고 고친다. 셋이 모두 같으면 통과한다는 것도 적는다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.typecheck`는 비어 있다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과
- 놓치던 세 장면은 종료 1과 파일 이름, 다른 파일만 바뀐 장면과 커밋으로 되돌린 장면은 종료 0이다(검증 세션이 돌린다)
- `tdd: false`인 까닭: 이 레포에는 테스트를 두지 않는다(ADR-072)

## 검증 절차

1. 구현 세션은 `bash scripts/syntax-check.sh`를 돌려도 된다. 그 밖의 확인은 검증 세션이 장면과 직접 돌린 출력으로 한다.
2. ARCHITECTURE.md 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/psf-unchanged/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- `scripts/hook-scenes.py`는 고치지 않는다. 검증 세션이 고친다. 새 테스트 파일도 만들지 않는다(CLAUDE.md 「검증」).
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이름 검사가 못 보는 길을 주석 · 커밋 · 메시지에 풀어 적지 않는다. 레포에는 개수만 적는다.
- 버전 파일을 고치지 않는다.
