# Step 16: approved-rule-lines

## 읽어야 할 파일

- `plugins/claude-harness/templates/CLAUDE.md.tmpl` 30 · 31줄

## 의도

- 사용자가 회고를 커밋하지 않기로 정해서, 새 프로젝트에 깔리는 글의 한 문장이 틀린 말이 됐다. 사용자가 질문함에서 줄마다 허락했다(2026-12-27)

## 작업

1. 30줄에서 「회고 초안은 그 PR의 커밋에 있다.」를 문장째 지운다. 새 문장은 넣지 않는다
2. 31줄의 「설계 세트가 없는 작업은 결정의 이유를 커밋에 한두 줄 쓴다.」를 「설계 세트가 없는 작업도 같은 `결정:` 꼴로 한두 줄 쓴다.」로 바꾼다

## Acceptance Criteria

- `CLAUDE.md.tmpl`의 diff가 위 둘뿐이고 글자가 같다
- 다른 규칙 파일과 규칙 틀의 diff가 0줄이다
- `bash scripts/syntax-check.sh` 종료 0
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072)

## 금지사항

- 규칙 후보를 옮기는 쪽의 줄과 `templates/seat/CLAUDE.md.tmpl`을 고치지 않는다. 사용자가 그대로 두기로 했다
