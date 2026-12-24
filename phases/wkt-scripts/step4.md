# Step 4: version-bump

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/wkt-2026-12-24/PRD.md: 「무엇을」
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「코드 지도」의 하네스 레포 `README.md` · 버전 파일 셋 행 · 「배포와 롤백」
- scripts/release.sh 머리 글(버전을 어디서 읽나)

## 의도

- 채우는 수용 조건: 없음(릴리스 준비)
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072). 수용 조건은 검증 세션이 장면으로 돌려 확인한다

## 작업

- 버전을 0.139.0으로 올린다. 고칠 곳은 `grep -rl '0\.138\.0' --exclude-dir=.git --exclude-dir=docs --exclude-dir=phases .` 로 찾는다. 시작한 때에는 셋이었다: `plugins/claude-harness/.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json` · `.claude/harness.json`. 찾은 것이 이 셋과 다르면 고치지 않고 검증 세션에 알린다
- 기준 브랜치의 버전이 그사이 0.138.0에서 올랐으면 고치지 않고 검증 세션에 알린다(번호는 지휘가 낸다)
- 하네스 레포 `README.md`에 훅 목록이나 스크립트 목록이 있으면 새 훅 둘(`worktree-read-first` · `shared-commit`)과 `worktree_files.py`를 더한다. 그런 목록이 없으면 손대지 않는다
- 릴리스 스크립트는 돌리지 않는다. 릴리스는 지휘가 본 클론에서 돌린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포에는 타입 검사 · 빌드 명령이 없다)
- `python3 -c "import json;json.load(open('.claude/harness.json'));json.load(open('.claude-plugin/marketplace.json'))"` 통과

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조: `docs/plans/wkt-2026-12-24/ARCHITECTURE.md`의 「경계와 의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wkt-scripts/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `plugins/claude-harness/templates/.claude/rules/**` · 템플릿 스택 규칙 · 장부 틀 · `CLAUDE.md.tmpl`)은 고치지 않는다(R-8).
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지난 세션에서 본 명령의 원문을 파일과 커밋에 쓰지 않는다(R-7). 이 묶음이 어디서 온 생각인지도 쓰지 않는다. 우리 말로 이유만 쓴다.
- 테스트 파일을 새로 쓰지 않는다(R-6, 이 레포의 ADR-072).
