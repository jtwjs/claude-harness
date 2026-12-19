# Step 2: three-places

## 읽어야 할 파일

- `CLAUDE.md`, `.claude/rules/non-obvious-patterns.md`
- `docs/plans/flw-2026-12-19/ARCHITECTURE.md`의 「불변 규칙」과 「코드 지도: 묶음 6」 절 전부
- `docs/plans/flw-2026-12-19/ADR.md`의 D9 · D20 · D21 · D22
- 고칠 파일. 경로는 따로 적지 않으면 `plugins/claude-harness/` 아래다

## 의도

- 채우는 수용 조건: AC-13
- tdd가 false인 이유: ADR-072

## 작업

1. `skills/sdd/references/design.md` 「설계서와 세 장」: 확정한 뒤의 순서에서 관문을 지난 다음에 `design` 카드를 낼 때인지 보는 걸음을 더한다. 꼴과 조건은 `learning-level.md`를 가리키고 다시 쓰지 않는다. 같은 파일의 흐름 그림에 이 걸음을 넣을지는 그림이 길어지지 않으면 넣는다
2. `skills/sdd-plan/SKILL.md` §5: 계획 승인에 보이는 것에 `design` 카드의 결과 줄을 더한다(낼 때를 지났으면)
3. `skills/sdd/references/ship.md`: 「학습 카드」 줄을 「카탈로그」로 바꾼다. PR을 만든 뒤 `review` → `retro` 순서로 낼 때인지 본다. 「늘 한 장」과 `design`을 다시 내는 글을 뺀다. 세 줄 요약을 쓰는 곳 이름도 맞춘다
4. `skills/sdd/references/reflect.md`: 개인 학습이 가는 곳을 카탈로그로 맞추고, 회고 때는 재료만 남기고 카드는 PR을 만든 뒤에 낸다고 쓴다
5. `skills/explain/SKILL.md`: 설명 글과 두 절의 「`sdd` 마무리가 학습 카드 재료로 읽을 때」를 PR 리뷰 카드의 재료로 맞춘다. 하는 일은 그대로다
6. `agents/code-reviewer.md` · `agents/root-cause-debugger.md`의 「카드 재료」: 가리키는 절 이름을 맞춘다. 디버거 보고는 `sdd` 안에서 불렀을 때만 `retro`의 재료가 되고, 밖이면 카드를 내지 않는다
7. `skills/tutorial` · `request-map` · `ledger-audit`의 `SKILL.md`: 「학습 카드:」 단락을 뺀다. 그 단락을 가리키는 다른 글이 있으면 같이 뺀다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 위 파일들에 「학습 카드」 · 「입구 카드」 · `source_kind=sdd` · `tutorial` 등 옛 종류 값이 카드를 내라는 뜻으로 남은 곳이 0이다
- 카드 꼴과 조건을 다시 쓴 글이 없다(`learning-level.md`를 가리킨다)

## 검증 절차

1. 검증 세션이 위 명령과 글 대조를 한다. 구현 세션은 문법 검사만 돌린다.
2. 결과는 검증 세션이 `phases/flw-catalog/index.json`에 적는다.

## 금지사항

- 카드를 거르는 기준, 뽑는 에이전트, 팀원 PR 입구를 만들지 않는다(D22). 실제로 카드를 뽑거나 보내지 않는다.
- 파일 이름 `learning-level.md` · `learning-lists.md`, 설정 칸 `secondBrain.*`, 꼬리표 `kind/catalog-entry`, `card:` 출력은 바꾸지 않는다.
- 새 훅과 테스트를 만들지 않는다. 규칙 파일, `docs/plans/`, `phases/`, `dotfiles/`, `evals/`, 레포 루트 `scripts/`를 고치지 않는다. hook 우회 금지. `~/.claude` 아래를 읽지 않는다.
