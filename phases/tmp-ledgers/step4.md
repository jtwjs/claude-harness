# Step 4: walk-through-upgrade

## 읽어야 할 파일

- docs/plans/plugin-tmp-ledgers-2026-12-25/PRD.md: 「수용 조건」의 AC-10
- plugins/claude-harness/skills/harness-init/SKILL.md: 업그레이드 표의 장부 행 · 「운영 장부 올리기」

## 의도

- 채우는 수용 조건: AC-10. 고친 절차가 이미 깐 레포에서 같은 물음을 두 번 만들지 않는지 본다

## 작업

- 검증 세션이 돈다. `kind: "measure"`이고 코드 변경이 없다
- 임시 폴더에 레포를 만들고, 고치기 전 틀(`origin/main`)로 장부 다섯 장을 깔아 결정 칸을 가짜 값으로 채운다
- 고친 절차 글대로 틀과 견준다. 더할 행 · 바꾸자고 보일 행 · 그대로 둘 행의 수와 이름을 `summary`에 남긴다
- 모델을 따로 부르지 않는다

## Acceptance Criteria

- 더할 행에 풀어 쓴 칸이 없다
- 바꾸자고 보일 행에 「운영 설정으로 띄우는 테스트」가 있다
- 채운 결정 칸이 한 글자도 바뀌지 않는다

## 검증 절차

1. 실행한 명령과 출력을 `phases/tmp-ledgers/index.json`의 `summary`에 남긴다

`tdd: false` 사유: 이 레포에는 테스트가 없다(ADR-072).

## 금지사항

- 실제로 쓰는 다른 레포의 장부를 읽거나 고치지 않는다
- 임시 레포와 스크립트를 이 레포에 남기지 않는다
