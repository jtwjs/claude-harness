# Step 7: fix-miss-scope-line

## 읽어야 할 파일

- plugins/claude-harness/skills/conductor/references/misses.md: 6줄과 「「기록」 줄」 절

## 의도

- 글 리뷰의 지적 a4eced2-1을 고친다. 파일 머리는 「난 날뿐」이라 하고 「기록」 절은 괄호도 적으라고 해서, 머리를 따르는 세션은 괄호를 안 적는다
- `tdd: false`. 까닭: 플러그인에는 테스트를 두지 않는다(ADR-072)

## 작업

`misses.md`의 한 줄만 바꾼다.

지금:

```
- 적는 것은 원인 · 장치 · 난 날뿐이다. 횟수 · 마지막 날 · 상태는 적지 않는다. `track_ledger.py state`가 계산한다
```

새 글:

```
- 적는 것은 원인 · 장치 · 난 날과, 「기록」 줄 끝 괄호의 칸이다. 횟수 · 마지막 날 · 상태는 적지 않는다. `track_ledger.py state`가 계산한다
```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git diff --numstat`이 `misses.md` 하나에 더한 줄 1 · 지운 줄 1이다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 적힌 새 글자를 다듬지 않는다. 「지금」의 글자가 정확히 한 번 나오지 않으면 멈추고 알린다
