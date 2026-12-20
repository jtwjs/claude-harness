# Step 8: scene-runs

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/rvw-2026-12-20/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1 ~ AC-11, AC-13 ~ AC-23, AC-25, AC-26
- docs/plans/rvw-2026-12-20/ARCHITECTURE.md: 「테스트 전략」
- plugins/claude-harness/hooks/lib/ · plugins/claude-harness/skills/sdd/scripts/review_call.py: 지금까지 만든 것

## 의도

- 채우는 수용 조건: AC-1 ~ AC-11, AC-13 ~ AC-23, AC-25, AC-26 — 실제 도구와 입력으로 돌려 본다

## 작업

- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072(훅 · 규칙 재설계 때까지 테스트를 걷어 낸다)). 장면 실행은 step 8이 한다
- 바꿀 파일이 없다. 검증 세션이 돌린다. 실행한 명령과 출력의 요점을 `summary`에 남긴다
- 돈이 안 드는 장면: 임시 레포와 가짜 `gh`로 AC-1 · 2 · 6 · 7 · 8 · 10 · 13 · 14 · 16 ~ 23 · 26을 돌린다. 막히는 장면과 통과하는 장면을 짝으로 둔다. 버전 줄 판정은 실제 PR 하나의 파일 응답으로 본다
- AC-9는 글을 쓰지 않은 에이전트가 옛 글과 새 글과 줄 지도를 견준다
- 유료 장면은 haiku 세 번까지다. 원격 없는 임시 레포에 작업 폴더의 플러그인을 붙여 돌린다. ① 첫 리뷰: AC-3 · 4 · 5 · 25 ② 검증 역할: AC-15 ③ 2회차 첫 리뷰: AC-11. 실패도 센다
- 세 번으로 못 덮은 조건은 「미확인」으로 적는다. 더 필요하면 지휘에 묻는다
- 실행마다 토큰 · 금액 · 걸린 시간을 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. `verify.typecheck`와 `verify.build`는 비어 있다)
- `summary`에 AC 번호마다 명령과 결과가 있다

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
