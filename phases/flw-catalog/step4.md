# Step 4: check-cards

## 읽어야 할 파일

- `CLAUDE.md`, `.claude/rules/non-obvious-patterns.md`
- `docs/plans/flw-2026-12-19/ARCHITECTURE.md`의 「불변 규칙」과 「코드 지도: 묶음 6」 절 전부
- `docs/plans/flw-2026-12-19/ADR.md`의 D9 · D20 · D21 · D22
- 고칠 파일. 경로는 따로 적지 않으면 `plugins/claude-harness/` 아래다

## 의도

- 채우는 수용 조건: AC-13
- tdd가 false인 이유: ADR-072

## 작업

검증 세션이 한다. 코드를 바꾸지 않는다.

1. 꼴만 맞춘 가짜 카드 셋(`design` · `review` · `retro`)과 옛 종류 카드 여섯을 검사에 넣는다. 꼴이 틀린 카드는 지금처럼 막히는지도 본다
2. 고치기 전 스크립트와 같은 입력으로 견준다. 달라지는 것은 `sdd`의 요약 줄 수뿐이어야 한다
3. 옛 이름과 옛 절 이름이 남은 곳을 찾는다
4. `sdd` 그림을 실제로 그려서 본다
5. 절차를 처음부터 차례로 따라가, 카드를 내는 때에 필요한 것(PR 번호 · 세 줄 요약 · 회고)이 이미 있는지 본다

실제로 뽑거나 보내지 않는다.

## Acceptance Criteria

- 위 다섯의 결과가 summary에 있다. 못 본 것은 못 봤다고 쓴다

## 검증 절차

1. 검증 세션이 위 명령과 글 대조를 한다. 구현 세션은 문법 검사만 돌린다.
2. 결과는 검증 세션이 `phases/flw-catalog/index.json`에 적는다.

## 금지사항

- 카드를 거르는 기준, 뽑는 에이전트, 팀원 PR 입구를 만들지 않는다(D22). 실제로 카드를 뽑거나 보내지 않는다.
- 파일 이름 `learning-level.md` · `learning-lists.md`, 설정 칸 `secondBrain.*`, 꼬리표 `kind/catalog-entry`, `card:` 출력은 바꾸지 않는다.
- 새 훅과 테스트를 만들지 않는다. 규칙 파일, `docs/plans/`, `phases/`, `dotfiles/`, `evals/`, 레포 루트 `scripts/`를 고치지 않는다. hook 우회 금지. `~/.claude` 아래를 읽지 않는다.
