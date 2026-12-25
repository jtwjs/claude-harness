# Step 2: real-environment

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-tmp-small-fix-2026-12-25/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-3 · AC-9
- docs/plans/plugin-tmp-small-fix-2026-12-25/ARCHITECTURE.md: 「테스트 전략」 · 「불변 규칙」의 R-1 · R-8

## 의도

- 채우는 수용 조건: AC-3 · AC-9 — 실제 명령과 실제 기록으로 본다

## 작업

- 검증 세션이 돈다. 구현 세션에 넘기지 않는다
- 이 컴퓨터의 실제 `gh api` 쓰기 149개와 읽기 71개를 고친 검사에 넣어 막힌 수와 까닭을 센다. 명령 글자는 레포에 옮기지 않는다
- 새 줄과 옛 줄이 섞인 기록의 사본으로 `scripts/hook-usage.sh` · `rule_log.py after-compact` · `pr_merge_ok.py`의 기록 읽기 · `review_call.py`를 돌려 고치기 전과 종료 코드를 견준다
- 훅 한 번에 뜨는 프로세스 수가 그대로인지 본다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.typecheck`는 비어 있다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과
- 읽기 0개 막힘. 나가는 글과 상관없는 까닭으로 막힌 쓰기 3개 이하. 기록을 읽는 스크립트의 종료 코드가 고치기 전과 같다
- `tdd: false`인 까닭: 이 레포에는 테스트를 두지 않는다(ADR-072)

## 검증 절차

1. 구현 세션은 `bash scripts/syntax-check.sh`를 돌려도 된다. 그 밖의 확인은 검증 세션이 장면과 직접 돌린 출력으로 한다.
2. ARCHITECTURE.md 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/psf-verify/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- `scripts/hook-scenes.py`는 고치지 않는다. 검증 세션이 고친다. 새 테스트 파일도 만들지 않는다(CLAUDE.md 「검증」).
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이름 검사가 못 보는 길을 주석 · 커밋 · 메시지에 풀어 적지 않는다. 레포에는 개수만 적는다.
- 버전 파일을 고치지 않는다.
