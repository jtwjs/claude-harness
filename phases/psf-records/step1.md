# Step 1: review-found-column

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-tmp-small-fix-2026-12-25/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-6 · AC-9
- docs/plans/plugin-tmp-small-fix-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-6 · R-7 · 「코드 지도」의 `review_status.py` · 「상세 설계」의 「기록 셋」 · 「기술 결정」의 리뷰 기록에 남기는 지적
- docs/hook-authoring.md

## 의도

- 채우는 수용 조건: AC-6 · AC-9 — 지적이 닫힌 뒤에도 등급과 자리를 센다

## 작업

- 바꿀 파일: `plugins/claude-harness/hooks/lib/review_status.py`
- `found_column(opened, new) -> dict`를 더한다. `new`의 번호마다 `opened[번호]`(`<등급> <글>`)에서 등급과 자리를 읽는다. 등급은 이미 있는 `closed_grade`를 쓴다
- `main`에서 `closed` 칸처럼 `try`로 감싸 `extra["found"]`에 넣는다. 오류가 나면 칸만 빠지고 줄 · 체크 · 종료 코드는 그대로다
- 장부를 한 번 더 읽거나 쓰지 않는다. `save` 호출 수를 늘리지 않는다
- 지적의 글은 새 칸에 넣지 않는다
- 자리 앞뒤의 백틱은 뗀다. 자리에 공백이 든 것은 읽지 않는다
- 머리 주석의 칸 설명 목록에 `found`를 더한다. 머지 판정과 올리는 체크는 이 칸을 쓰지 않는다고 적는다
- 가린 샘플(보고 줄): `- [abc1234-1] 🟡 규칙 없음 src/a.py:3 — 문제 — 근거 src/b.py:9` · `- [abc1234-2] ⚠️ 확인 필요 규칙 없음 설명만 있음 — 근거 src/c.py:7`. 첫째의 `at`은 `src/a.py:3`이고 둘째에는 `at`이 없다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.typecheck`는 비어 있다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과
- 자리가 있는 지적에만 `at`이 있고 지적의 글은 `found`에 없다(검증 세션이 돌린다)
- `tdd: false`인 까닭: 이 레포에는 테스트를 두지 않는다(ADR-072)

## 검증 절차

1. 구현 세션은 `bash scripts/syntax-check.sh`를 돌려도 된다. 그 밖의 확인은 검증 세션이 장면과 직접 돌린 출력으로 한다.
2. ARCHITECTURE.md 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/psf-records/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- `scripts/hook-scenes.py`는 고치지 않는다. 검증 세션이 고친다. 새 테스트 파일도 만들지 않는다(CLAUDE.md 「검증」).
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이름 검사가 못 보는 길을 주석 · 커밋 · 메시지에 풀어 적지 않는다. 레포에는 개수만 적는다.
- 버전 파일을 고치지 않는다.
