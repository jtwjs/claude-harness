# Step 3: doctor-config-checks

`P/`는 `plugins/claude-harness/`다.

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/doctor-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-10
- docs/plans/doctor-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-9 · R-10 · 「상세 설계」의 「점검 스크립트」
- P/skills/harness-doctor/SKILL.md: §0 · §1(1-b 포함) · §7(7-a ~ 7-d). **무엇을 ⚠️ · 🔴로 볼지는 이 글이 정본이다**
- P/skills/harness-doctor/scripts/doctor.py(step 2의 결과)
- P/templates/.claude/harness.json · P/templates/.claude/settings.json · P/templates/CLAUDE.md.tmpl · P/templates/.github/workflows/ci.yml
- P/templates/stacks/README.md: 「판정」 · 「장부」 · 「옮김표」
- P/skills/harness-init/scripts/fill_ci.py · P/hooks/lib/verify_busy.py: `verify`의 두 꼴(단일 앱 · 앱별)을 읽는 법

## 의도

- 채우는 수용 조건: AC-10의 버전 · 설정 쪽
- `tdd: false`: 이 레포에는 새 테스트를 쓰지 않는다(ADR-072)

## 작업

`doctor.py`에 검사를 더한다. 글이 기계 판정으로 정하지 않은 자리는 아래대로 한다.

- **0 버전과 키 차이**: 버전이 비었거나 다르면 ⚠️. 키 차이 두 줄은 `detail`에 싣고, 키 차이만 있으면 `알림`이다. 견줄 버전은 이 `doctor.py`가 든 플러그인의 `plugin.json`이다
- **1 검증 명령**: 비어 있지 않은 `verify` 명령의 글자가 `CLAUDE.md`에 그대로 있나 본다. 없으면 ⚠️와 그 키 이름이다. `CLAUDE.md`의 제목에 「검증」이 든 절의 코드 블록 줄 가운데 어느 `verify` 값과도 같지 않은 것도 ⚠️다(빈 줄 · `#` 줄 · 뒤에 붙은 `# 설명`은 뺀다). 앱별 꼴 · 섞인 꼴 · root 폴더 · `$step.test` 판정은 글대로다. `$comment`는 키로 보지 않는다
- **1-b CI 워크플로**: `.github/workflows/ci.yml`이 없으면 `해당 없음`이다. YAML 라이브러리가 없으니 줄 단위로 `jobs:` 아래 잡 이름 · `working-directory:` · `run:`만 읽는다. 여러 줄 `run: |`는 그 안의 줄을 하나씩 견준다. 설치 단계의 명령처럼 `verify`의 값이 아닌 것은, 틀(`P/templates/.github/workflows/ci.yml`)이나 스택 팩의 CI 셋업에 같은 줄이 있으면 뺀다. 그래도 가를 수 없는 줄은 ⚠️가 아니라 `확인 못 함`이다. 플레이스홀더는 🔴다
- **7-a 스택 팩과 장부**: 판정표를 코드로 옮긴다. 빌드 파일은 git이 추적하는 파일에서만 찾고 `templates/` · `node_modules/` · `fixtures`가 든 경로는 뺀다. `stacks` 키가 아예 없는 `harness.json`이면 「팩이 없다」를 ⚠️가 아니라 `알림`으로 낸다. `paths:`가 0개 파일에 맞는지는 13번 규칙 검사가 알리니 여기서 다시 세지 않는다. 「미정」 · 「배포 전」 수는 `알림`이다
- **7-b 릴리스 · 7-c gitignore**: 글대로다. gitignore는 글자가 아니라 `git check-ignore --no-index -q`로 본다. 다만 `.git/info/exclude`에만 있으면 ⚠️다(다른 클론에는 없다)
- **7-d 확인받기**: 글대로다. `Bash(…)` 꼴이 아닌 줄은 `확인 못 함`이다. `settings.json`이 없으면 `해당 없음`이다
- 검사 번호는 글자 그대로 `0` · `1` · `1-b` · `7-a` · `7-b` · `7-c` · `7-d`다
- 레포의 검증 명령을 돌리지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`)
- 하네스를 깐 임시 레포에서 버전 · `CLAUDE.md`의 검증 명령 · CI의 `run` · 플레이스홀더 · 없는 `make` 타깃을 하나씩 깨뜨리면 그 자리가 나오고, 되돌리면 그 줄이 없어진다
- 단일 앱 꼴과 앱별 꼴에서 모두 돈다
- 이 레포에서 돌린 결과에 사실과 다른 ⚠️ · 🔴가 없다. 구현 세션은 이 레포의 출력과 줄마다의 판단을 같이 보낸다

## 검증 절차

1. 검증 세션이 임시 레포에서 하나씩 깨뜨리고 되돌린다
2. 결과는 검증 세션이 `phases/doctor-script/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 금지
- 이 레포의 ⚠️를 없애려고 다른 파일을 고치지 않는다
- 플러그인 스크립트가 개발 쪽 파일을 불러오지 않는다
- `~/.claude` 아래(대화 기록 · 설정)를 읽지 않는다. 스킬이 시키는 플러그인 글은 예외다
