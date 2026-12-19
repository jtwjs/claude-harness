# Step 1: guard-human-items

## 읽어야 할 파일

- `CLAUDE.md`, `.claude/rules/non-obvious-patterns.md`, `docs/hook-authoring.md`
- `docs/plans/flw-2026-12-19/ARCHITECTURE.md`의 불변 규칙과 「코드 지도: 묶음 2」
- `docs/plans/flw-2026-12-19/DESIGN-DOC.md`의 「머지 전에 멈춰 볼 것」
- `plugins/claude-harness/hooks/lib/pr_merge_ok.py`, `plugins/claude-harness/hooks/block-dangerous-bash.sh` 143~173줄

## 의도

- 채우는 수용 조건: AC-9. 사람이 볼 것이 남은 PR은 확인 없이 머지되지 않는다.
- tdd가 false인 이유: ADR-072.

## 작업

1. `plugins/claude-harness/hooks/lib/pr_merge_ok.py`에 조건 하나를 더한다. 자리는 Risk Score 판정 바로 뒤다. 걸리면 `report`다.
   - 본문은 이미 읽은 `pr["body"]`를 쓴다. `gh`를 더 부르지 않는다.
   - 본문이 글이 아니면(목록 등) 예외로 죽지 않고 `report`로 낸다. 빈 값은 지금처럼 Risk Score 판정이 막는다.
   - 코드 블록(`FENCE`)과 짝이 맞는 HTML 주석은 빼고 본다. 줄 머리 코드 블록 표시의 개수가 홀수면 어디까지 코드인지 모르므로 `report`다.
   - 줄바꿈이 `\r\n`이어도 같은 판정이 난다.
   - 절: 제목 줄(`#` 1~6개)에 「사람이 볼 것」이 든 곳부터, 같은 단계이거나 더 높은 다음 제목 앞까지다. 절이 여럿이면 모두 본다. 절 안의 작은 제목은 절을 끝내지 않는다.
   - 남은 항목: ① 체크하지 않은 체크칸 줄(들여 써도 센다. 목록 표시는 `-` `*` `+`와 번호) ② 들여 쓰지 않은 목록 줄인데 체크칸이 없는 것.
   - 세지 않는 것: `[x]` · `[X]` 줄, 줄 끝이 `건너뜀` 또는 `건너뜀: <이유>`인 줄, 「없음」으로 시작하는 목록 줄. 기준 글 속에 「건너뜀」이라는 낱말이 있을 뿐인 줄은 남은 항목이다.
   - 절이 없으면 통과다(설계 D6).
   - 이유 글은 `「사람이 볼 것」 N개 남음` 꼴이다. 항목의 글은 옮기지 않는다. 확인 창에 PR 본문의 글이 섞이지 않게 하려는 것이다.
2. 같은 파일 머리 설명의 조건 목록에 더한다. 조건 개수를 적은 말(「조건 네 개」 · 「이 넷뿐」)은 개수 없이 고친다. 근거에 ADR-077 D6을 적는다.
3. `plugins/claude-harness/hooks/block-dangerous-bash.sh` 143줄 주석: 조건 이름에 더하고 개수를 뺀다. 훅의 동작은 바꾸지 않는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션의 경우표 28개가 모두 기대대로다. 고치기 전에는 11개가 틀렸다
- `block-dangerous-bash.sh`에서 바뀐 줄은 주석뿐이다

## 검증 절차

1. 검증 세션이 위 명령과 경우표를 돌린다. 구현 세션은 문법 검사만 돌린다.
2. 결과는 검증 세션이 `phases/flw-merge-stop/index.json`에 적는다.

## 금지사항

- 있는 조건(규칙 파일 · Risk Score · CI 체크 · 리뷰 체크)의 판정과 차례를 바꾸지 않는다.
- 새 훅 · 새 파일 · 테스트를 만들지 않는다.
- 규칙 파일과 소유 경로 밖을 고치지 않는다. hook 우회 금지. `~/.claude` 아래를 읽지 않는다.
