# Step 3: silent-scoring

`tdd: false` 사유: ADR-072. 있는 장면 모음의 장면(`hks-fake-readiness-days`)으로 본다.

## 읽어야 할 파일

- CLAUDE.md · docs/hook-authoring.md
- plugins/claude-harness/hooks/weekly-readiness-check.sh · hooks/lib/active-repo.sh
- plugins/claude-harness/skills/harness-doctor/scripts/doctor.py의 `check_score`

## 의도

- 점수가 떨어졌다는 세션 시작 알림을 뺀다(사용자, 2026-12-26). 채점은 조용히 남긴다. 점검의 「점수」 칸이 이 훅이 쌓은 앞 점수와 견주기 때문이다(지휘, 트랙 추천 수용, 2026-12-26). 수용 조건: 앞 점수가 떨어진 활발한 레포에서 표준 출력이 0이고, 그날 채점 결과가 생긴다.

## 작업

경로 앞의 `plugins/claude-harness/`는 줄였다.

1. `hooks/weekly-readiness-check.sh`
   - 뺀다: 직전 두 리포트 비교 · 알림 글 · 권고 파일 쓰기 · 본 날짜 기록 · 그것만 쓰는 변수.
   - 남긴다: 본 레포(메인 워크트리) 기준 · 리포트 폴더를 git에서 빼기 · 14일 간격과 활발한 레포 판정 · 같은 날 두 번 안 띄우기 · 뒤에서 채점 · 실패하면 빈 날짜 폴더 지우기 · `CLAUDE_READINESS_SYNC`.
   - `HOOK_RESULT`는 채점을 시작하면 `scoring`, 아니면 `clean`이다.
   - 옛 판이 남긴 파일 둘을 지운다: `$HINT_DIR/$HINT_KEY.readiness` · `$HINT_DIR/$HINT_KEY.readiness-seen`. 그 둘 말고는 지우지 않는다.
   - 머리 주석을 지금 하는 일에 맞게 다시 쓴다. 채점을 남긴 까닭을 한 줄 적는다.
2. `skills/harness-doctor/scripts/doctor.py`의 `check_score` 안 주석 하나를 고친다: 「채점 훅은 마지막 두 점수를 견줘 떨어짐을 알린다」는 이제 틀리다. 마지막 두 점수 중 높은 것과 견주는 코드는 그대로 두고, 그 까닭(가장 최근 것만 보면 이미 떨어진 점수와 견주게 된다)만 남긴다.

채점 기준(`score.py`)은 건드리지 않는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션: 위 장면 통과

## 검증 절차

1. 구현 세션은 `bash scripts/syntax-check.sh`만 돌린다. `python3 scripts/hook-scenes.py`와 판정 스크립트는 검증 세션이 돌린다.
2. 결과는 검증 세션이 `index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · `scripts/hook-scenes.py` 수정 금지. 장면은 검증 세션이 이미 커밋했다. 틀렸다고 보면 이유를 보내고 멈춘다.
- 설치된 플러그인 폴더(`~/.claude/plugins/`)를 고치지 않는다. `~/.claude` 아래의 대화 기록 · 원장 · 설정을 읽거나 지우지 않는다.
- 새 테스트를 쓰지 않는다. 버전 파일 셋은 고치지 않는다(검증 세션이 PR 직전에 한다).
- 공개 레포다. 사람 이름 · 홈 경로 · 지휘 자리의 내용을 쓰지 않는다.
- 규칙 파일(`.claude/rules/**` · `CLAUDE.md`)은 고치지 않는다.
