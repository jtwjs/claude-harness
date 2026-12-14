# Step 3: real-env-review

## 읽어야 할 파일

- docs/rvp-2026-12-14/PRD.md 「수용 조건」 AC-6 👤 · 「왜」 성공지표

## 의도

- 채우는 수용 조건: AC-6의 사람이 볼 것 재료 — 실제 저장 폴더로 `review BE`를 돌린 출력에 안 푼 12-11 HTML이 없고 FE 파일이 섞이지 않는다

## 작업 (검증 세션이 돈다, 읽기만)

1. 실제 저장 폴더의 파일 목록 수를 `ls | wc -l`로 잰다(전)
2. 바뀐 스크립트로 `python3 plugins/claude-harness/skills/explain/scripts/learn_path.py review BE` · `review FE` · `review` · `review 기타`를 돌려 출력을 그대로 summary에 남긴다
3. 같은 명령을 0.72.0 설치본 스크립트로 돌린 출력(비포)과 나란히 적는다
4. 파일 목록 수를 다시 잰다(후). 전과 같아야 한다 — `review`는 아무것도 만들지 않는다
5. `solved`는 실제 폴더에서 부르지 않는다(경로만 내지만, 실제 학습 이름으로 부를 일이 없다)

## Acceptance Criteria

- `kind: "measure"`, `tdd: false` — 변경 0이 정상. summary에 실행한 명령과 출력, 파일 수 전후를 적는다
- 기대: 지금 폴더에 풀이 기록 · 틀린 목록이 0개라, 바뀐 스크립트의 past 줄은 0줄이다(비포 5줄)

## 금지사항

- 실제 저장 폴더에 쓰거나 지우지 않는다(14일 안 된 파일 보호).
- `~/.claude` 아래 대화 기록 · 원장 · 설정을 읽지 않는다.
