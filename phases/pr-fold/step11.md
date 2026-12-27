# Step 11: fix-review-one

`C/`는 `plugins/claude-harness/skills/conductor/`다.

## 읽어야 할 파일

- `C/scripts/track_ledger.py`의 `MISREAD`와 그것을 쓰는 곳 · `C/scripts/rule_candidates.py`의 `read_queue` · `C/references/session-end.md` 13~28줄 · `plugins/claude-harness/skills/sdd/references/ship.md` 22~34줄

## 의도

- 첫 리뷰의 🟡 셋을 고친다. 채우는 수용 조건: AC-8 · AC-13

## 작업

1. 코드 438ee20-1: 대기 줄을 쓰는 쪽이 다른 칸의 글을 막는 잣대를, 읽는 쪽이 칸을 가르는 잣대와 같게 한다. 읽는 쪽은 줄을 ` / `로 나눠 앞뒤 빈칸을 뗀 조각이 `규칙 후보:`로 시작하면 칸으로 본다. 지금 쓰는 쪽은 ` / 규칙 후보: `만 막아 `aa / 규칙 후보:bb`와 `aa /  규칙 후보: bb`가 지나간다. `보낸 쪽:`도 같은 잣대로 막는다. 머리 글의 설명도 맞춘다
2. 코드 438ee20-2: `read_queue`의 `put`에서, 줄의 레포를 하나라도 알고 그 안에 물은 레포가 없으면 내지도 세지도 않는다. 물은 레포가 들어 있고 둘 이상이면 지금처럼 「어느 레포인지 모름」이다
3. 글 438ee20-1: `session-end.md` 21줄의 명령이 범위의 앞을 `ship.md` 28~29줄처럼 머지 앞의 기준 브랜치 커밋(`baseRefOid`)으로 쓴다. 둘레의 다른 명령은 그대로 둔다

## Acceptance Criteria

- 칸 글에 `aa / 규칙 후보:bb` · `aa /  규칙 후보: bb` · `aa / 보낸 쪽:bb`를 주면 까닭을 내고 멈추며 대기함이 그대로다. `aa/규칙 후보: bb`와 `규칙 후보: 를 말로 적은 글`은 지금처럼 적힌다(읽는 쪽이 칸으로 보지 않는다)
- 허브를 같이 쓰는 두 레포의 줄은 그 허브를 안 쓰는 레포에 나오지 않고 종료 코드를 올리지 않는다. 같이 쓰는 레포에는 「어느 레포인지 모름」으로 나온다
- 머지 커밋으로 합친 임시 레포에서 21줄의 명령이 지운 커밋을 낸다
- `bash scripts/syntax-check.sh` 종료 0
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072)

## 금지사항

- 이 셋 밖을 고치지 않는다. 테스트를 쓰지 않는다
