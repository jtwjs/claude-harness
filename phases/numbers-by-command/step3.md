# Step 3: find-next-version

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「수용 조건」의 AC-13
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ARCHITECTURE.md: 「경계 · 의존 방향」 · 「상세 설계」의 「이름과 번호」
- plugins/claude-harness/skills/conductor/scripts/next_adr.py(step 2)
- .claude/harness.json · plugins/claude-harness/.claude-plugin/plugin.json · .claude-plugin/marketplace.json

## 의도

- 채우는 수용 조건: AC-13(버전). 두 트랙이 같은 버전을 쓰지 않게 하고, 버전 파일 셋을 함께 고친다

## 작업

`tdd: false`. 사유: 이 레포에 새 테스트를 쓰지 않는다(ADR-072).

새 `scripts/next-version.py`. 이 레포에서만 쓰는 개발 쪽 명령이다. 플러그인 글에서 이 파일을 가리키지 않는다. 개발 쪽은 플러그인 파일을 불러도 된다.

```text
next-version.py <minor|patch>     원격 main과 열린 PR 머리의 plugin.json에서 가장 큰 버전의 다음 번호
next-version.py --write <X.Y.Z>   버전 파일 셋을 함께 고친다
stdout  찾기: 번호 한 줄 · 쓰기: 없음
stderr  찾기: 가장 큰 버전을 찾은 곳(main 또는 PR #N)과 아래 한계 줄 · 쓰기: 고친 파일
Exit    0 됨 · 1 못 읽은 곳이 있음, 또는 쓰지 못함(셋 다 그대로) · 2 사용법 오류
```

- 버전은 숫자 셋(`X.Y.Z`)이고 숫자로 견준다(0.99.0 < 0.100.0). 꼴이 다르면 못 읽은 것이다. minor는 가운데를 올리고 끝을 0으로, patch는 끝을 올린다
- PR을 읽고 머리를 받는 것은 step 2의 함수를 부른다. 로컬 브랜치 · 워크트리 · `FETCH_HEAD`를 바꾸지 않는 조건도 같다
- 한 곳이라도 못 읽으면 번호를 내지 않고 못 읽은 곳을 다 알린다
- 번호를 낼 때마다 한계 한 줄을 낸다: `PR이 아직 없는 번호는 모른다. 이미 내준 번호가 있으면 그보다 큰 번호를 쓴다`
- `--write`가 고치는 칸: `.claude/harness.json`의 `harness.version` · `plugin.json`의 `version` · `marketplace.json`에서 이름이 `claude-harness`인 플러그인의 `version`. `marketplace.json`의 `metadata.version`은 고치지 않는다
- 고치는 파일은 지금 폴더가 아니라 스크립트가 놓인 레포의 것이다. `--write`는 플러그인 파일을 불러오지 않는다
- 셋이 지금 같은 값이고 받은 번호가 그보다 클 때만 쓴다. 아니면 까닭을 알리고 종료 1이다. 셋을 다 확인한 뒤 쓰기 시작한다. 그 칸의 값 말고는 글자(들여쓰기 · 줄 끝)가 그대로다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 실패 0
- 임시 레포에서 `--write` 뒤 `git diff --numstat`이 파일마다 1줄 더함 · 1줄 지움이다

## 검증 절차

1. 검증 세션이 가짜 gh와 임시 git 레포로 직접 돌려 출력과 종료 코드를 본다
2. 결과를 `phases/numbers-by-command/index.json`에 적는다(구현 세션은 적지 않는다)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정과 추가 금지
- 이 워크트리에서 `--write`를 부르지 않는다. 버전은 PR 직전에 검증 세션이 올린다. 돌려 볼 때는 임시 폴더의 사본에서 부른다
