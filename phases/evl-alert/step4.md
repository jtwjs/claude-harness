# Step 4: fix-target-repo-and-empty-model

## 읽어야 할 파일

- CLAUDE.md 「구조」
- docs/evl-2026-12-06/ADR.md ADR-045 「결정」 D3(2026-12-06 리뷰 W1 반영판)
- plugins/claude-harness/skills/harness-doctor/scripts/eval_baseline.py (고칠 파일)
- plugins/claude-harness/skills/harness-doctor/SKILL.md §8(하네스 레포를 `plugins/claude-harness/`로 가르는 선례) · §11(고칠 절)
- hooks/tests/test_eval_baseline.py (읽기만 — 이 step의 테스트)

## 의도

- 채우는 수용 조건: AC-3 · AC-6 — 리뷰 1회차 🟡 둘을 고친다
  - W1: 하네스를 깐 대상 레포에 같은 이름 `evals/baseline.json`이 있으면 지금은 「확인 못 함」이 뜬다. 「해당 없음」이어야 한다
  - 빈 모델 ID: 세션이 빈 값을 넘기면 지금은 거짓 알림이 뜬다. 「확인 못 함」이어야 한다

## 작업

1. `eval_baseline.py`
   - 판정 맨 앞에서 `<root>/plugins/claude-harness/.claude-plugin/plugin.json`이 파일로 있는지 본다. 없으면 `해당 없음: 하네스 레포가 아님 (plugins/claude-harness 없음)`, 종료 0. 기준점 파일은 읽지 않는다
   - 그다음 지금 기존 순서(기준점 파일 없음 → 해당 없음 · 읽기 · 비교)
   - 지금 모델 ID를 다듬은 값이 비면 `확인 못 함: 지금 모델 ID가 비어 있음`, 종료 2. 기준점 비교보다 먼저 본다(표지 확인 다음)
   - docstring의 종료 코드 설명에 위 두 경우를 더한다
2. `SKILL.md` §11
   - 첫 문단의 「레포에 `evals/baseline.json`(…)이 없으면(하네스를 깐 대상 레포) 스크립트가 「해당 없음」을 낸다」를 「하네스 레포(`plugins/claude-harness/`가 있는 레포)가 아니거나 `evals/baseline.json`(…)이 없으면 스크립트가 「해당 없음」을 낸다」로 고친다
   - 한 줄 더한다: 지금 모델 ID를 모르면 스크립트를 돌리지 않고 「확인 못 함 — 모델 ID 모름」으로 적는다. 추측한 값을 넣지 않는다
   - 플러그인 글 규칙: 개발 쪽 파일 · ADR 번호 앞에 「하네스 레포」를 붙인다

## Acceptance Criteria

- `verify."$step".test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 빈 모델 ID는 드문 입력이라 테스트를 두지 않고 다음 실제 환경 step에서 손으로 본다(레포 「필요한 테스트」 3)
  - 비정상 입력: `test_target_repo_with_same_name_file_is_not_applicable`
  - 실패 경로: 해당 없음: 깨진 기준점 파일은 step 3에서 손으로 봤다
  - 상태 전이: `test_different_model_alerts` · `test_same_model_with_context_suffix_is_quiet`(하네스 레포 표지를 둔 판으로 바뀜)
  - 동시성: 해당 없음: 파일 하나를 읽기만 한다

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돌린다. 구현 쪽은 테스트를 돌리지 않는다
2. 결과는 검증 세션이 `phases/evl-alert/index.json` step 4에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일(`hooks/test.sh` · `hooks/tests/**` · `hooks/test-map.tsv`) 수정 금지
- 알림을 띄우는 비교 규칙(ADR-045 D1 · D2)은 이 step에서 바꾸지 않는다. 바뀐다면 별도 step이다
- 쌓기만 하는 기록은 고치지 않는다. `~/.claude` 아래를 읽지 않는다
- 커밋 메시지에 머지 명령 글자를 쓰지 않는다
