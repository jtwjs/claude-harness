# Step 6: real-env-rerun

## 읽어야 할 파일

- phases/pgf/step4.md (같은 절차)
- plugins/claude-harness/skills/tutorial/SKILL.md · references/page-map.md (step 5 결과)

## 의도

- 채우는 수용 조건: AC-5를 다시 본다. AC-1 ~ AC-4 · AC-6 · AC-8이 그대로인지 같이 본다. AC-10 재료를 새로 만든다

## 작업

검증 세션이 돈다. step 4 「작업」 1~7을 그대로 따른다(새 맥락 에이전트 · 같은 입력 · 같은 금지). 다른 점:

- AC-5 판정: 연관 페이지가 셈에 드는 페이지의 절반(7쪽)을 넘는 페이지를 센다. 같은 묶음 안 연관은 빼고 센다(묶음 안 같은 API는 한 줄로 쓰는 규칙이라). 0이어야 한다. 마이 ↔ 설문 짝이 남아야 한다. 설문 · oauth 콜백 페이지의 연관이 이름 단위 시제품(스크래치 `page_api4.py`)과 같은지 본다
- 이동 표의 미들웨어 줄이 코드 증거(주장 아님)로 나오는지 본다
- 시제품과 다른 페이지 수를 다시 센다(비목표 「스크립트 넣기」 다시 볼 조건)
- 결과 HTML 경로는 step 4와 다른 새 경로다. 지휘 보고 「사람이 볼 것」에는 이 새 경로를 쓴다

## Acceptance Criteria

- step 4와 같은 셈 · 확인을 `summary`에 남긴다. 깨진 것을 찾으면 수정 step을 만든다
- tdd: false · kind: measure — 실행해 보는 step이라 바꿀 파일이 없다

## 검증 절차

1. 검증 세션이 위 작업을 실제로 돌린다.
2. 결과는 `phases/pgf/index.json`의 step 6 `summary`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 금지.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 만든 HTML · 제품 재료 · 시제품 스크립트 · 그 경로는 레포에 커밋하지 않는다. 견본 대상 레포 · 재료 폴더에는 쓰지 않는다.
