# Step 3: real-env-send

## 읽어야 할 파일

- docs/lcd-2026-12-17/PRD.md 수용 조건 AC-5 · AC-7 · AC-8
- `plugins/claude-harness/docs/learning-level.md` 「보내기」(step 2 결과)

## 의도

- 채우는 수용 조건: AC-5 · AC-7 · AC-8 — 실제 세션으로 이 트랙 카드를 보내 이름 겹침 · 못 닿음 동작을 리뷰 전에 본다

## 작업

검증 세션이 돈다(구현 세션에 넘기지 않는다). 실행한 명령과 출력을 `summary`에 남긴다.

1. 이 트랙 카드를 새 꼴로 스크래치 파일에 쓰고 `python3 plugins/claude-harness/scripts/catalog_card.py check <파일>`을 돌린다(워크트리 사본). 출력 JSON을 PR 본문 재료로 둔다(AC-5)
2. `python3 plugins/claude-harness/scripts/catalog_card.py to`로 실제 설정의 이름을 읽는다. 종료 1이면 그 출력을 남기고 지휘에 설정 칸을 요청한다(설정 파일은 이 세션이 고치지 않는다)
3. `ListAgents`에서 그 이름 줄 수와 `offline` 표시를 적는다. 「보내기」대로 `offline`이 아닌 줄의 `[ref]`로 카드를 보낸다. `SendMessage` 결과 글을 적는다(AC-7)
4. AC-8: 꺼짐 · 보류 · 거절을 실제로 만들 수 없으면 만들지 않는다(다른 세션을 끄거나 모드를 바꾸지 않는다). 「보내기」 절 글이 이 경우 카드를 보고에 남기고 한 줄을 다는지 대조하고 「미확인」으로 적는다

## Acceptance Criteria

- 위 1 ~ 4의 명령 · 출력이 `summary`에 있다. AC-8은 「미확인」 또는 실제 출력

## 검증 절차

1. 검증 세션이 직접 돌리고 `phases/lcd/index.json` step 3에 적는다

## 금지사항

- 실제 설정 파일 · 다른 세션을 고치거나 끄지 않는다
- 저장소 세션의 실제 이름 · 저장소 안 경로를 레포 · PR 본문에 쓰지 않는다(이름은 「저장소 세션」으로 가린다)
