# Step 1: catalog-doc

## 읽어야 할 파일

- `CLAUDE.md`, `.claude/rules/non-obvious-patterns.md`
- `docs/plans/flw-2026-12-19/ARCHITECTURE.md`의 「불변 규칙」과 「코드 지도: 묶음 6」 절 전부
- `docs/plans/flw-2026-12-19/ADR.md`의 D9 · D20 · D21 · D22
- 고칠 파일. 경로는 따로 적지 않으면 `plugins/claude-harness/` 아래다

## 의도

- 채우는 수용 조건: AC-13
- tdd가 false인 이유: ADR-072

## 작업

1. `docs/learning-level.md`
   - 제목과 머리글: 「학습 카드」를 「카탈로그」로 바꾼다. 한 장은 「카탈로그 카드」, 줄여서 「카드」다. 내는 자리는 설계 · PR 리뷰 · 회고 셋이라고 쓴다
   - 열쇠 줄에 `work`를 더한다. 꼭 있어야 하는 여덟 키는 그대로이고 `work`는 없어도 된다. 뜻은 코드 지도의 글대로다. 카드 꼴의 예는 새 종류 값으로 바꾼다
   - 「작업 요약」의 `sdd` · 분석 스킬 줄을 세 자리의 글로 바꾼다
   - 「입구 카드」 절을 「내는 자리」 절로 바꾼다. 표는 코드 지도 「내는 때와 재료」이고, 누가 쓰고 보내는지 열도 남긴다. 검토 표의 답을 이 절에 규칙으로 옮긴다. 「카드 재료」 꼴과 보안 줄은 남긴다
   - 「보내기」의 첫 줄을 「카탈로그 — <source_kind> <repo> pr <pr>」로 바꾼다. 분석 스킬을 말하는 줄은 뺀다
2. `docs/learning-lists.md`: 제목과 이름을 맞춘다. `source_kind` 목록은 `design` · `review` · `retro` 셋이다. 옛 값은 쌓인 카드에 남아 있고 새로 내지 않는다고 목록 밖의 한 줄로 쓴다(이 절에서 `- `로 시작하는 줄은 스크립트가 값으로 읽는다)
3. `scripts/catalog_card.py`: 설명 글의 이름을 맞추고, `sdd`만 요약 3줄이던 규칙을 뺀다(모두 1 ~ 3줄). 다른 동작은 바꾸지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 세 파일에 「학습 카드」와 「입구 카드」가 0곳이다
- 검토 표의 답 일곱이 문서에 규칙으로 있다(첫 줄 글자는 바꾼 글자로)

## 검증 절차

1. 검증 세션이 위 명령과 글 대조를 한다. 구현 세션은 문법 검사만 돌린다.
2. 결과는 검증 세션이 `phases/flw-catalog/index.json`에 적는다.

## 금지사항

- 카드를 거르는 기준, 뽑는 에이전트, 팀원 PR 입구를 만들지 않는다(D22). 실제로 카드를 뽑거나 보내지 않는다.
- 파일 이름 `learning-level.md` · `learning-lists.md`, 설정 칸 `secondBrain.*`, 꼬리표 `kind/catalog-entry`, `card:` 출력은 바꾸지 않는다.
- 새 훅과 테스트를 만들지 않는다. 규칙 파일, `docs/plans/`, `phases/`, `dotfiles/`, `evals/`, 레포 루트 `scripts/`를 고치지 않는다. hook 우회 금지. `~/.claude` 아래를 읽지 않는다.
