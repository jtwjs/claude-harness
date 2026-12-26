# Step 5: fix-after-trial

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「수용 조건」의 AC-9 · AC-10
- plugins/claude-harness/skills/sdd/references/reflect.md
- plugins/claude-harness/skills/sdd/SKILL.md
- plugins/claude-harness/skills/pr-write/references/body-template.md

## 의도

- 채우는 수용 조건: AC-9 · AC-10. 글 시험과 맞대기가 찾은 세 자리를 고친다

## 작업

- `tdd: false`. 까닭: 이 레포는 플러그인에 새 테스트를 두지 않는다(하네스 레포 ADR-072)
- 아래 「지금 글자」를 「새 글자」로 바꾼다. 찾은 곳이 하나가 아니면 고치지 않고 알린다

### 5-1. `plugins/claude-harness/skills/sdd/references/reflect.md`

지금 글자:

`````text
에서 사고 앞뒤 줄만 임시 폴더의 파일로 떼어 그 경로를 준다.
`````

새 글자:

`````text
에서 사고 앞뒤 줄과 규칙이 실린 줄(세션 앞부분, 압축 뒤, `paths:`에 맞는 파일을 연 자리에 있다)을 임시 폴더의 파일로 떼어 그 경로를 준다. 규칙이 실린 줄이 빠지면 「안 실림」과 「실렸지만 안 지킴」을 못 가른다. 찾아도 규칙이 실린 줄이 없으면 그 사실을 떼어 낸 파일 첫 줄에 적고 부른다.
`````

### 5-2. `plugins/claude-harness/skills/sdd/SKILL.md`

지금 글자:

`````text
없음. 규칙 후보 · 승격 후보 · 출구 조건은 마무리에서 보인다
`````

새 글자:

`````text
없음. 규칙 후보 · 장치 제안 · 승격 후보 · 출구 조건은 마무리에서 보인다
`````

### 5-3. `plugins/claude-harness/skills/pr-write/references/body-template.md`

지금 글자:

`````text
한 줄(감사에서 넘친 줄 · 「감사 못 함」 · 
`````

새 글자:

`````text
한 줄(「사고 판정 못 함」 · 감사에서 넘친 줄 · 「감사 못 함」 · 
`````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git diff --name-only`에 위 세 파일만 있다

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돌리고, 바뀐 세 줄을 옛 글과 맞댄다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 규칙 파일 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록은 고치지 않는다
