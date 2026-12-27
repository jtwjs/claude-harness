# Step 17: draft-doc-gaps

## 읽어야 할 파일

- `plugins/claude-harness/skills/sdd/references/reflect.md` 「1. 회고 1장」
- `plugins/claude-harness/skills/sdd/references/ship.md` 「⑤ 마무리(SHIP)」 · 「올릴 것」
- `plugins/claude-harness/skills/conductor/references/session-end.md` 「작업의 끝」 4번

## 의도

- 새 맥락 에이전트 셋이 15단계의 글을 따라 하다가 추측한 곳 가운데, 회고를 잃거나 초안을 못 찾게 되는 넷만 메운다

## 작업

있는 문장 안에서 고친다. 새 문단을 만들지 않는다.

1. `reflect.md`: 작업 폴더 이름을 `phases/<묶음>/index.json`에서만 읽게 돼 있다. `phases/`를 지운 뒤에는 `docs/plans/`에 남은 이 작업의 폴더 이름이나, 세트를 지운 커밋 메시지의 `설계 세트:` 줄에서 읽는다고 잇는다
2. `reflect.md`: 「이미 보낸 회고가 틀린 것으로 드러나면 바로잡는다」를, 보낸 뒤에 더할 일이 생긴 때도 들게 넓힌다. 알리는 길은 뒤에 이미 있는 셋 그대로다. 초안을 지운 뒤에도 이 길을 쓴다. 파일을 다시 만들지 않는다
3. `ship.md`: PR을 만든 뒤 할 일에, 이끄는 세션이 회고 초안의 절 제목에 PR 번호를 채운다는 것을 넣는다. 번호가 없으면 지휘가 허브에서 그 절을 못 찾는다. `reflect.md`에 같은 말이 있으면 한쪽만 남긴다
4. `session-end.md` 4번: 「올림 반영」 줄은 있는데 허브에 그 PR의 절이 없으면, 초안을 남기고 저장소 세션에 그 PR 번호를 알린다

## Acceptance Criteria

- 넷이 각각 한 자리에만 있다
- 15단계의 AC가 같은 결과를 낸다. 바뀐 플러그인 글의 글자 수 합이 15단계 앞의 72791자를 넘지 않는다. 넘으면 뜻이 겹치는 말을 줄이고, 그래도 넘으면 숫자를 알린다
- `bash scripts/syntax-check.sh` 종료 0
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072)

## 금지사항

- 규칙 파일과 규칙 틀, 코드를 고치지 않는다
- 시험에서 나온 나머지 추측은 고치지 않는다. 허브를 두 레포가 같이 쓰는 경우의 고침도 더하지 않는다
