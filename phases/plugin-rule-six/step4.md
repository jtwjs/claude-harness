# Step 4: read-as-new-session

## 읽어야 할 파일

- docs/plans/plugin-rule-six-2026-12-28/PRD.md: 「수용 조건」
- 바뀐 글 열 개

## 의도

- 채우는 수용 조건: AC-3 · AC-4 · AC-5 · AC-6. AC 명령이 통과해도 글이 통하는지는 새 맥락이 읽어야 안다
- `tdd: false` 사유: 측정 step이다

## 작업

- 검증 세션이 돈다. 실제 환경에서 돌릴 동작은 해당 없음: 글만 바뀐다. 그 대신 아래를 본다
- AC-3: `test-reader`에 `reflect.md`와 `ship.md`를 따로 주고, 막힌 지점이 하나 있는 작업을 따라 하게 한다. `reflect.md` · `ship.md` · `plan.md` · `doc-trial.md` · `review-criteria.md`의 올리기 전 글 시험과 같은 부름으로 센다. 두 번 부르지 않는다
- AC-4 · AC-5: 새 맥락 에이전트 하나에 두 틀과 `harness-gaps`를 주고, 함정 한 줄의 꼴과 후보를 세는지를 묻는다. 기대하는 답을 알려 주지 않는다
- AC-6: 허락받은 카드의 「After」와 `git diff`의 더한 줄을 글자로 견준다

## Acceptance Criteria

- 넷 모두의 결과와 돌린 명령을 `summary`에 적는다. 하나라도 어긋나면 수정 step을 만든다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `bash scripts/syntax-check.sh`와 판정 스크립트를 돌리지 않는다. `git diff`와 `git grep`은 돌려도 된다
2. 「불변 규칙」과 견준다
3. 결과는 검증 세션이 `phases/plugin-rule-six/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(로그 · 회고 · 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다
- 고치다 본 다른 빈칸은 채우지 않고 끝 메시지에 적는다
