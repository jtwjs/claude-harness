# Step 3: real-env-alert

## 읽어야 할 파일

- docs/evl-2026-12-06/ADR.md ADR-045 「결정」
- plugins/claude-harness/skills/harness-doctor/SKILL.md §11

## 의도

- 채우는 수용 조건: AC-4(손 확인) · AC-6 — 실제 레포와 실제 기준점 파일로 알림이 나오고 · 안 나오는 장면을 리뷰 전에 본다
- kind: measure · tdd: false. 검증 세션이 돈다

## 작업

검증 세션이 레포 루트에서 아래를 돌리고 명령 · 출력 · 종료 코드를 `summary`에 남긴다. 유료 실행은 없다.

1. `python3 plugins/claude-harness/skills/harness-doctor/scripts/eval_baseline.py claude-opus-5-6` → 종료 1 · 한 줄 알림
2. 같은 명령에 `claude-opus-5-5` · `claude-opus-5-5[1m]` → 종료 0 · 알림 없음
3. 임시 폴더(스크래치)에 `evals/baseline.json`을 깨진 JSON으로 두고 `--root <임시 폴더>` → 종료 2 · 「확인 못 함」
4. 기준점 파일이 없는 임시 폴더에 `--root` → 종료 0 · 「해당 없음」
5. §11 글대로 이 세션이 자기 모델 ID를 넣어 한 번 부르고, 그 결과 줄을 doctor 보고 꼴(✅ / ⚠️ / 확인 못 함 / 해당 없음)로 적는다

## Acceptance Criteria

- 1~5의 종료 코드와 줄이 ADR-045 「결정」 D1~D3과 같다. 다르면 수정 step을 만든다

## 검증 절차

1. 결과는 검증 세션이 `phases/evl-alert/index.json` step 3에 적는다

## 금지사항

- 레포의 `evals/baseline.json`을 고치지 않는다(깨진 파일은 임시 폴더에만)
- `~/.claude` 아래를 읽지 않는다
