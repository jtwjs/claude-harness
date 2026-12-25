# Step 1: add-scenes

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-tmp-small-fix-2026-12-25/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1 · AC-2 · AC-4 · AC-5 · AC-6 · AC-7 · AC-8 · AC-10
- docs/plans/plugin-tmp-small-fix-2026-12-25/ARCHITECTURE.md: 「코드 지도」의 `scripts/hook-scenes.py` · 「테스트 전략」

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-4 · AC-5 · AC-6 · AC-7 · AC-8 · AC-10 — 확인을 다시 돌릴 수 있게 장면으로 남긴다

## 작업

- 검증 세션이 돈다. 구현 세션에 넘기지 않는다
- `scripts/hook-scenes.py`에 이 일의 장면만 더한다. 훅 기록의 레포 칸을 견주는 키(`log_repo`)를 더한다
- 고치기 전 훅에도 같은 장면을 돌려, 새 장면이 옛 동작을 잡는지 본다. 앞뒤 출력을 `summary`에 적는다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.typecheck`는 비어 있다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과
- `python3 scripts/hook-scenes.py` 종료 0 · `--self-check` 종료 0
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
