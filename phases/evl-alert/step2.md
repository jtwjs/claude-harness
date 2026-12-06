# Step 2: doctor-section

## 읽어야 할 파일

- CLAUDE.md 「구조」(플러그인 글에서 개발 쪽 파일을 가리킬 때는 앞에 「하네스 레포」를 붙인다)
- docs/evl-2026-12-06/ADR.md ADR-045 「결정」
- docs/evl-2026-12-06/DESIGN-DOC.md 「8. 상황별 동작」 · 「10. 상세 설계」
- plugins/claude-harness/skills/harness-doctor/SKILL.md 전체(§8 「하네스 레포에서만 본다」 · §10 결과 표 꼴이 선례)
- plugins/claude-harness/skills/harness-doctor/scripts/eval_baseline.py (step 1 결과, 읽기만)

## 의도

- 채우는 수용 조건: AC-6 — `harness-doctor`가 하네스 레포에서 세션 모델 ID를 판정 스크립트에 넘기고 결과를 한 줄로 싣는다
- tdd: false 이유: 스킬 글만 바뀐다. 글의 경로 · 링크는 `@docs` 묶음(`plugin-paths` 등)이 `$step.test`로 본다

## 작업

1. `plugins/claude-harness/skills/harness-doctor/SKILL.md`에 `## 11. 덜기 점검 알림` 절을 §10 뒤 · `## 출력` 앞에 더한다. 담을 것:
   - 하네스 레포에서만 본다. 레포에 `evals/baseline.json`(하네스 레포의 덜기 점검 기준점, 하네스 레포 ADR-045)이 없으면 「해당 없음」
   - 세션이 자기 모델 ID(세션 안내에 적힌 정확한 모델 ID)를 넣어 한 번 돌린다: `python3 "${CLAUDE_PLUGIN_ROOT}/skills/harness-doctor/scripts/eval_baseline.py" "<지금 모델 ID>"`
   - 결과 표(§10 꼴): 종료 0 · 「해당 없음」 → 「해당 없음」과 이유 / 종료 0 · 그 밖 → ✅ / 종료 1 → ⚠️ 줄을 그대로 싣고, 덜기 점검은 비용을 확인한 뒤 사람이 돌린다(하네스 레포 `evals/README.md`)고 한 줄 / 종료 2 → 「확인 못 함」과 이유
   - eval을 돌리지 않는다. 기준점 파일을 고치지 않는다
2. 같은 파일 첫 본문 줄 「아래 §0~§10 검사를 한다」를 「§0~§11」로 고친다
3. 「출력」 절의 「확인 못 함」 대상 목록(`7-d · §9 · §10`)에 `§11`을 더한다

## Acceptance Criteria

- `verify."$step".test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다
- 검증 세션이 새 절을 읽어 대조한다: 명령의 스크립트 경로가 실재 · 종료 코드 셋이 ADR-045 「결정」 D3과 같음 · 「하네스 레포에서만」 문장이 있음

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돌린다. 구현 쪽은 테스트를 돌리지 않는다
2. 결과는 검증 세션이 `phases/evl-alert/index.json` step 2에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- `harness-doctor` SKILL.md의 다른 절(§0~§10)은 고치지 않는다(위 작업 2 · 3의 두 곳만 예외)
- 쌓기만 하는 기록은 고치지 않는다. `~/.claude` 아래를 읽지 않는다
- 커밋 메시지에 머지 명령 글자를 쓰지 않는다
