# Step 6: real-env-alert-after-fix

## 읽어야 할 파일

- docs/evl-2026-12-06/ADR.md ADR-045 「결정」 D1 ~ D4
- plugins/claude-harness/skills/harness-doctor/SKILL.md §11

## 의도

- 채우는 수용 조건: AC-1 ~ AC-4 · AC-6 — 수정 step 4 · 5 뒤 실제 레포와 임시 폴더로 다시 본다
- kind: measure · tdd: false. 검증 세션이 돈다

## 작업

검증 세션이 레포 루트에서 아래를 돌리고 명령 · 출력 · 종료 코드를 `summary`에 남긴다. 유료 실행은 없다. 임시 폴더는 실행마다 새 이름으로 만든다(지우지 않는다).

1. 실제 레포: `claude-opus-5-6` → 종료 1 · `claude-opus-5-5` → 종료 0 · 빈 값 → 종료 2
2. 임시 하네스 레포(표지 + 기준점): `fire` 5-5(2026-11-26) · `outcome` 5-6(2026-12-10)에 지금 5-6 → 종료 0, 지금 5-5 → 종료 1
3. 같은 날짜 두 칸(모델 다름) → 지금이 어느 쪽이든 종료 1
4. `date`가 없는 칸 → 종료 2
5. 표지 없는 폴더에 같은 이름 파일 → 종료 0 「해당 없음」
6. §11 글대로 이 세션 모델 ID로 한 번 → doctor 보고 꼴 한 줄

## Acceptance Criteria

- 1~6이 ADR-045 「결정」 D1 ~ D4와 같다. 다르면 수정 step을 만든다

## 검증 절차

1. 결과는 검증 세션이 `phases/evl-alert/index.json` step 6에 적는다

## 금지사항

- 레포의 `evals/baseline.json`을 고치지 않는다
- `~/.claude` 아래를 읽지 않는다
