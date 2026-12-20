# Step 9: compare-reviewers

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/rvw-2026-12-20/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-24
- docs/plans/rvw-2026-12-20/ARCHITECTURE.md: 「테스트 전략」
- docs/plans/rvw-2026-12-20/DESIGN-DOC.md: 질문 8(비교 방법은 이 줄에만 있다)

## 의도

- 채우는 수용 조건: AC-24 — 새 리뷰어가 나빠지지 않았는지 머지 전에 본다

## 작업

- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072(훅 · 규칙 재설계 때까지 테스트를 걷어 낸다)). 장면 실행은 step 8이 한다
- 바꿀 파일이 없다. 검증 세션이 돌린다
- PR #236 · #238 · #250 · #251의 첫 독립 리뷰 때 커밋을 찾아, 원격 없는 임시 레포에 그 상태를 만든다
- 옛 리뷰어는 main의 에이전트 글, 새 리뷰어는 이 브랜치의 글이다. 모델 · effort · diff · 의도 글을 같게 둔다. 첫 리뷰끼리만 견주고 검증 역할은 넣지 않는다
- 한 번씩 모두 8번이다. 실패한 실행도 센다. 8번을 넘지 않는다
- 첫 실행의 토큰과 금액을 본 뒤 이어 간다. 예상(한 번 7만 토큰쯤)의 세 배를 넘으면 멈추고 지휘에 알린다
- 세는 것: PR에 적힌 지적 가운데 다시 찾은 수 · 새로 낸 지적 수 · 토큰 · 금액 · 걸린 시간. 다시 찾았는지는 파일과 문제의 뜻으로 가르고, 애매한 것은 따로 적는다
- 한 번씩이라 흔들리는 폭은 못 가린다고 표 아래에 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. `verify.typecheck`와 `verify.build`는 비어 있다)
- `summary`에 네 PR의 표가 있다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `verify.test`와 판정 스크립트를 돌리지 않는다. 자기가 만든 스크립트를 임시 폴더에서 손으로 돌려 보는 것은 된다.
2. ARCHITECTURE 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/rvw-review/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 추가 금지.
- 루트 `CLAUDE.md`와 `.claude/rules/`는 고치지 않는다. `CLAUDE.md`는 사용자가 검증 세션에 직접 말한 뒤 검증 세션이 고친다.
- 다른 트랙의 파일(`hooks/hypothesis-gate.sh` · `hooks/lib/ledger.py`)과 버전 파일은 고치지 않는다.
- 쌓기만 하는 기록(`docs/absorb-log.md` · `.claude/observations.md` · `docs/plans/` · `phases/`)은 이름을 바꿀 때도 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다.
- 공개 레포다. 사람 이름 · 회사 식별자 · 실제 컴퓨터 경로를 쓰지 않는다.
- 훅에 거절당하면 거절문에 있는 꼴로 한 번만 다시 부르고, 또 거절당하면 멈추고 검증 세션에 알린다.
