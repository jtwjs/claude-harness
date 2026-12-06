# Step 1: baseline-check

## 읽어야 할 파일

- CLAUDE.md 「구조」(의존 방향: 플러그인 스크립트는 개발 쪽 파일을 불러오지 않는다)
- docs/evl-2026-12-06/ADR.md ADR-045 「결정」
- docs/evl-2026-12-06/DESIGN-DOC.md 「10. 상세 설계」(기준점 파일 꼴 · 판정 스크립트)
- docs/evl-2026-12-06/ARCHITECTURE.md 「불변 규칙」
- plugins/claude-harness/skills/harness-init/scripts/seat_check.py (읽기만 — 플러그인 스크립트의 머리 docstring · 종료 코드 꼴 선례)
- hooks/tests/test_eval_baseline.py (읽기만 — 이 step의 테스트)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-5 — 기준점 파일을 만들고, 모델 ID가 다를 때만 한 줄 알림을 내는 판정 스크립트를 둔다. AC-4(깨진 파일)는 같은 스크립트가 맡고 실제 환경 step에서 손으로 본다

## 작업

1. 새 파일 `plugins/claude-harness/skills/harness-doctor/scripts/eval_baseline.py`
   - 사용: `python3 eval_baseline.py <지금 모델 ID> [--root <레포 폴더>]`. `--root` 기본값은 지금 폴더
   - `<root>/evals/baseline.json`을 읽기만 한다. 파일을 쓰지 않고 네트워크를 쓰지 않는다. 개발 쪽 파일을 import하지 않는다
   - 모델 ID 다듬기: 앞뒤 공백을 떼고, 끝의 `[...]` 꼬리(예: `[1m]`)를 뗀다. 기준점 값과 지금 값 둘 다 같은 규칙으로 다듬는다
   - 결과(표준 출력 한 줄 + 종료 코드):
     - 파일 없음 → `해당 없음: evals/baseline.json 없음 (하네스 레포에서만 본다)`, 종료 0
     - JSON이 아님 · 최상위가 객체가 아님 · 비어 있지 않은 칸(`fire` · `outcome` 중 값이 `null`이 아닌 것)이 하나도 없음 · 그런 칸에 문자열 `model`이 없음 → `확인 못 함: <이유>`, 종료 2
     - 비어 있지 않은 칸의 모델이 모두 지금 모델과 같음 → `같음: 기준점 모델 <모델>`, 종료 0
     - 하나라도 다름 → `⚠️ 덜기 점검을 돌릴 때 — 기준점 <칸> <모델>[ · <칸> <모델>] · 지금 <지금 모델>`, 종료 1. 다른 칸만 적는다. 칸 순서는 `fire` → `outcome`
   - 머리 docstring에 사용법 · 종료 코드 · ADR-045를 적는다
2. 새 파일 `evals/baseline.json` — 아래 값 그대로(ADR-020 ⑤-2 · ADR-045, 값의 출처는 `docs/harness-checkup-2026-11-25/ADR.md` 「첫 점검 결과」)

   ```json
   {
     "fire": {"model": "claude-opus-5-5", "claude_code": "2.1.332", "harness": "0.41.0", "judge_model": null, "date": "2026-11-26", "source": "docs/harness-checkup-2026-11-25/ADR.md"},
     "outcome": null
   }
   ```

## Acceptance Criteria

- `verify.typecheck` · `verify.build` 없음. `python3 -m py_compile <스크립트>`는 돌려도 된다
- `verify."$step".test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `test_no_baseline_file_is_not_applicable`
  - 비정상 입력: `test_same_model_with_context_suffix_is_quiet`
  - 실패 경로: 해당 없음: 깨진 기준점 파일은 드문 입력이라 테스트를 두지 않고 step 3에서 손으로 본다(레포 「필요한 테스트」 3, `docs/test-trim-2026-11-30/ADR.md:62`)
  - 상태 전이: `test_different_model_alerts`
  - 동시성: 해당 없음: 파일 하나를 읽기만 한다

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돌린다. 구현 쪽은 테스트를 돌리지 않는다
2. ARCHITECTURE 「불변 규칙」 대조(파일 안 씀 · 네트워크 없음 · 버전 차이로 알리지 않음)
3. 결과는 검증 세션이 `phases/evl-alert/index.json` step 1에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일(`hooks/test.sh` · `hooks/tests/**` · `hooks/test-map.tsv`) 수정 금지
- 쌓기만 하는 기록(`docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래를 읽지 않는다
- `harness-doctor` SKILL.md는 이 step에서 고치지 않는다(step 2)
- 커밋 메시지에 머지 명령 글자를 쓰지 않는다
