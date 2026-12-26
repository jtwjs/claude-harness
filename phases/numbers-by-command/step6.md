# Step 6: fix-after-trial

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「수용 조건」의 AC-9 · AC-10 · AC-12
- plugins/claude-harness/skills/conductor/references/dispatch.md
- plugins/claude-harness/skills/conductor/references/decisions.md

## 의도

- 채우는 수용 조건: AC-9 · AC-10. 글 시험과 맞대기에서 나온 빈틈을 메운다. 돌던 트랙의 이름을 줄이면 장부와 PR이 그 트랙을 못 찾는다

## 작업

`tdd: false`. 사유: 플러그인에 테스트를 두지 않는다(하네스 레포 ADR-072).

### 자리 1: `plugins/claude-harness/skills/conductor/references/dispatch.md`

지금

```text
화면에서 이름이 잘려 다른 트랙과 헷갈리겠으면 열기 전에 `<트랙>`을 줄이고, 그 글자가 든 곳(브랜치 · 세션 이름 · 지시문 파일 이름)도 같이 바꾼다. 아니면 그대로 연다.
```

바꾼 뒤

```text
보통은 그대로 연다. 아래가 모두 맞을 때만 이름을 줄인다: 이 트랙을 처음 연다 · 한도까지의 앞 글자가 떠 있는 다른 트랙과 같다 · 이 이름을 장부나 다른 트랙의 지시문에 아직 안 적었다. 줄일 때는 `<주제>`만 줄이고 `<역할>`은 두며, 브랜치(`git branch -m`) · 세션 이름 · 지시문 파일의 이름과 그 안의 옛 이름을 같이 고친 뒤 2를 다시 한다. 이미 돌던 트랙의 이름을 바꾸면 장부와 PR에서 그 트랙을 찾지 못한다.
```

### 자리 2: `plugins/claude-harness/skills/conductor/references/decisions.md`

지금

```text
종료 1이면 번호를 내지 않고, 표준 오류에 나온 까닭과 함께 사용자에게 묻는다. 네 곳 중 읽지 못한 곳이 있거나 번호를 하나도 못 찾은 때다.
```

바꾼 뒤

```text
명령이 번호를 내지 않으면(종료 코드가 0이 아니다) 지어 내지 않고, 표준 오류에 나온 까닭과 함께 사용자에게 묻는다. 네 곳 중 읽지 못한 곳이 있거나 번호를 하나도 못 찾은 때다. 지휘 설정에 지휘 자리가 없으면 장부는 「없음」이고 읽지 못한 것이 아니다.
```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 실패 0
- 바꾼 뒤 글자가 그대로 있다

## 검증 절차

1. 검증 세션이 새 글자를 견주고, 고친 줄을 새 맥락으로 한 번 더 시험한다
2. 결과를 `phases/numbers-by-command/index.json`에 적는다(구현 세션은 적지 않는다)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
