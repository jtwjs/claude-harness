# Step 3: reports-and-diagram

## 읽어야 할 파일

- `CLAUDE.md`, `.claude/rules/non-obvious-patterns.md`
- `docs/plans/flw-2026-12-19/ARCHITECTURE.md`의 「불변 규칙」과 「코드 지도: 묶음 6」 절 전부
- `docs/plans/flw-2026-12-19/ADR.md`의 D9 · D20 · D21 · D22
- 고칠 파일. 경로는 따로 적지 않으면 `plugins/claude-harness/` 아래다

## 의도

- 채우는 수용 조건: AC-13
- tdd가 false인 이유: ADR-072

## 작업

1. `templates/.claude/references/track-brief.md`: 보고 순서와 「학습 카드」 칸을 「카탈로그」로 바꾼다. 칸에는 `design` · `review` · `retro` 카드와 결과 줄, 안 낸 카드의 이유 줄을 싣는다
2. `skills/conductor/SKILL.md` · `references/doorbell.md` · `references/seat.md`: 이름을 맞춘다. 지휘가 카드를 넘기거나 거르지 않는다는 뜻은 그대로다
3. `skills/sdd/SKILL.md`
   - 한 줄 흐름과 단계 표의 「학습 카드」를 맞추고, 설계 확정 뒤에 카드가 나오는 것을 보인다
   - 「한 줄 흐름」 아래에 mermaid 그림 하나를 넣는다: 설계 → 🙋 설계 확정 → 계획 → 🙋 계획 승인 → 구현 → 리뷰 → 회고 → 🙋 마무리 → PR. 카탈로그 카드가 나오는 자리를 표시한다. 계획 뒤와 구현 뒤에 점선으로 「규칙 판정 · 아직 없음」을 단다. 상자는 열다섯을 넘기지 않는다
   - 단계 표에는 빈 단계를 더하지 않는다. 점선은 멈추는 곳이 아니라고 한 줄 쓴다
   - 흐름을 고칠 때만 `references/flow.md`를 읽으라고 한 줄로 가리킨다
4. `skills/sdd/references/flow.md`(새 파일): 「만드는 쪽 · 읽는 쪽」 표. 열은 단계 · 만드는 것 · 만드는 쪽 · 읽는 쪽. 재료는 설계서 「2. 단계 표(지금)」이고, 묶음 1 ~ 6에서 바뀐 **지금** 모습으로 쓴다. 지금 플러그인 글에서 확인한 것만 쓴다. 뺀 기록(예상 채점 · step 복사본 · 회고 파일)은 넣지 않는다. 증거 숫자와 판정 열은 옮기지 않는다. 읽는 쪽이 없는 것을 새로 만들지 않는다고 맨 위에 한 줄 쓴다. 60줄 안이다
5. 레포 루트 `README.md`: 흐름 그림의 「학습 카드」를 맞춘다. 그 줄만 고친다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `plugins/`와 `README.md`에 「학습 카드」와 「입구 카드」가 0곳이다
- `sdd` 그림에 점선 자리 둘과 「아직 없음」이 있고, 단계 표의 줄 수가 그대로다

## 검증 절차

1. 검증 세션이 위 명령과 글 대조를 한다. 구현 세션은 문법 검사만 돌린다.
2. 결과는 검증 세션이 `phases/flw-catalog/index.json`에 적는다.

## 금지사항

- 카드를 거르는 기준, 뽑는 에이전트, 팀원 PR 입구를 만들지 않는다(D22). 실제로 카드를 뽑거나 보내지 않는다.
- 파일 이름 `learning-level.md` · `learning-lists.md`, 설정 칸 `secondBrain.*`, 꼬리표 `kind/catalog-entry`, `card:` 출력은 바꾸지 않는다.
- 새 훅과 테스트를 만들지 않는다. 규칙 파일, `docs/plans/`, `phases/`, `dotfiles/`, `evals/`, 레포 루트 `scripts/`를 고치지 않는다. hook 우회 금지. `~/.claude` 아래를 읽지 않는다.
