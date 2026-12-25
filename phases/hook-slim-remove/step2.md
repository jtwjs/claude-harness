# Step 2: version-line-only

`tdd: false` 사유: ADR-072. 있는 장면 모음의 장면(`hks-fake-cadence` · `hks-cadence-version-only` · `hks-cadence-same-version`)으로 본다.

## 읽어야 할 파일

- CLAUDE.md · docs/hook-authoring.md
- plugins/claude-harness/hooks/cadence-reminder.sh · hooks/lib/doc_scope.py(지울 것)
- plugins/claude-harness/skills/harness-doctor/scripts/doctor.py의 `ALWAYS_LIMIT` · `line_counts`

## 의도

- 세션 시작 알림을 하네스 버전 차이 한 줄만 남긴다(사용자, 2026-12-26). 수용 조건: 고침 커밋 · 글 크기가 옛 문턱을 넘은 레포에서도 버전 차이 줄만 나오고, 버전이 같으면 출력이 0이다.

## 작업

경로 앞의 `plugins/claude-harness/`는 줄였다.

1. `hooks/cadence-reminder.sh`: 버전 차이 부분만 남긴다. 파일 이름과 훅 기록 이름(`cadence-reminder`)은 그대로 둔다. 앞뒤 기록을 같은 이름으로 세려는 것이다.
   - 뺀다: 고침 커밋 축 · 크기 축 · 그날 첫 세션 지시 · 권고 파일 쓰기 · 그것만 쓰는 변수와 상수.
   - 남긴다: 빠지는 경로(git 없음 · 레포 아님 · 설정 없음)와 그 `HOOK_RESULT` · 버전을 못 읽으면 조용히 넘어감 · 출력 JSON의 꼴(`systemMessage`와 `additionalContext`) · 글자 `⚠️ 하네스 X → Y, /harness-init 업그레이드 모드`.
   - `HOOK_RESULT`는 다르면 `drift`(상세 `X→Y`), 같으면 `clean`이다.
   - 옛 판이 남긴 상태줄 권고 파일 둘을 지운다: `$HINT_DIR/$HINT_KEY` · `$HINT_DIR/$HINT_KEY.doctor-date`(`HINT_DIR` · `HINT_KEY`의 식은 지금 그대로). 그 둘 말고는 지우지 않는다. 안 지우면 옛 권고가 상태줄에 계속 뜬다는 까닭을 주석에 적는다.
   - 머리 주석을 지금 하는 일에 맞게 다시 쓴다. `docs/hook-authoring.md`의 칸을 따른다. 알림을 뺀 까닭 한 줄(알림이 점검 실행으로 이어지지 않았다)을 남긴다.
2. `hooks/lib/doc_scope.py`를 `git rm` 한다. 부르는 곳이 이 훅뿐이다.
3. `skills/harness-doctor/scripts/doctor.py`(지휘 승인, 2026-12-26. 아래 줄만 고친다):
   - `line_counts`가 훅 파일에서 읽던 두 값을 이 파일의 상수로 옮긴다: `CLAUDE_MAX_LINES = 80` · `RULES_MAX_LINES = 400`. 훅 파일 읽기와 못 읽었을 때의 `Unknown`은 없앤다. 출력 글자는 그대로다.
   - `ALWAYS_LIMIT` 줄에서 훅을 가리키는 주석을 고친다.
4. `skills/harness-doctor/SKILL.md`: 없앤 세션 시작 알림을 가리키는 말 둘을 맞춘다(지휘 승인, 2026-12-26). 32행에서 「세션 시작 알림처럼」을, 36행에서 「훅과」를 뺀다. 다른 줄은 고치지 않는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션: 위 장면 셋 통과 · `doctor.py`의 「줄 수」 줄이 앞뒤로 같다
- `git grep -nE "doc_scope|SCOPE_MAX_BYTES" -- plugins docs scripts` 0줄

## 검증 절차

1. 구현 세션은 `bash scripts/syntax-check.sh`만 돌린다. `python3 scripts/hook-scenes.py`와 판정 스크립트는 검증 세션이 돌린다.
2. 결과는 검증 세션이 `index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · `scripts/hook-scenes.py` 수정 금지. 장면은 검증 세션이 이미 커밋했다. 틀렸다고 보면 이유를 보내고 멈춘다.
- 설치된 플러그인 폴더(`~/.claude/plugins/`)를 고치지 않는다. `~/.claude` 아래의 대화 기록 · 원장 · 설정을 읽거나 지우지 않는다.
- 새 테스트를 쓰지 않는다. 버전 파일 셋은 고치지 않는다(검증 세션이 PR 직전에 한다).
- 공개 레포다. 사람 이름 · 홈 경로 · 지휘 자리의 내용을 쓰지 않는다.
- 규칙 파일(`.claude/rules/**` · `CLAUDE.md`)은 고치지 않는다.
