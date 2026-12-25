# Step 4: doctor-doc-checks

`P/`는 `plugins/claude-harness/`다.

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/doctor-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-10
- docs/plans/doctor-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-9 · R-10 · 「상세 설계」의 「점검 스크립트」
- P/skills/harness-doctor/SKILL.md: §2 · §3 · §4 · §5 · §6 · §12. **무엇을 ⚠️로 볼지는 이 글이 정본이다**
- P/skills/harness-doctor/scripts/doctor.py(step 3까지의 결과)
- P/scripts/rule_index.py: 규칙 파일의 머리(`paths:`)와 본문 크기를 읽는 함수. 쓸 수 있으면 불러 쓴다
- P/hooks/cadence-reminder.sh: `CLAUDE_MAX_LINES` · `RULES_MAX_LINES`
- P/templates/.claude/README.md · P/templates/.claude/rules/non-obvious-patterns.md · P/skills/harness-init/references/renames.tsv

## 의도

- 채우는 수용 조건: AC-10의 경로 · 참조 쪽
- `tdd: false`: 이 레포에는 새 테스트를 쓰지 않는다(ADR-072)

## 작업

`doctor.py`에 검사를 더한다. 글이 기계 판정으로 정하지 않은 자리는 아래대로 한다.

- **2 경로와 참조, 정방향**
  - 보는 글: `CLAUDE.md` · `.claude/README.md` · `.claude/references/**/*.md` · `.claude/rules/**/*.md`. 코드 블록 안은 보지 않는다. 플러그인 틀의 같은 이름 파일(`CLAUDE.md`는 `CLAUDE.md.tmpl`)에 같은 줄이 있으면 그 줄을 건너뛴다
  - 후보: 마크다운 링크의 대상과 백틱 안의 글자. 빈칸이나 `< > { } * $ …`가 든 것, `://`가 든 것, `~` · `/` · `@` · `-`로 시작하는 것은 뺀다. 끝의 `:줄` · `#제목`은 떼고 본다. 백틱은 `/`가 들었을 때만 본다
  - 찾는 자리: 레포 폴더 · 그 글의 폴더 · `.claude/` · git이 추적하는 경로의 뒷부분. 하나라도 있으면 실재한다. 없지만 git이 무시하는 경로면 건너뛴다
  - 실재하지 않는 링크는 🔴, 첫 폴더 이름이 레포에 있는 백틱 경로는 ⚠️다. 첫 폴더 이름도 레포에 없는 백틱 글자는 경로가 아닐 수 있다. 개수를 `알림` 한 줄로 내고 글자는 `detail`에 싣는다. 이때 2번의 ✅ 줄에도 「판정 안 한 글자 N개」를 붙인다. 안 본 것이 ✅로 읽히면 안 된다
  - 백틱 글자가 이름 바꿈 표의 옛 스킬 이름과 같으면(앞의 `/` · `claude-harness:`는 떼고 본다) ⚠️이고, 고치는 법은 표의 「지금」 칸이다. 흔한 낱말인 `harness`는 뺀다
  - 13번 규칙 검사가 이미 낸 규칙 파일의 줄은 되풀이하지 않는다
- **2 역방향 · 옛 지시문 틀 사본**: 글대로다. 역방향은 references 파일의 이름이 `CLAUDE.md`나 `.claude/rules/**`에 나오는지로 본다
- **3 빈 축적소**: 글대로다. HTML 주석은 비어 있는 것으로 본다. `---` 줄이 없으면 머리를 뺀 전체를 본다
- **4 라우팅 표**: `.claude/README.md`가 없으면 `해당 없음`이다. 첫 표의 둘째 열에서 백틱 글자 가운데 영문 소문자 · 숫자 · `-` · `:`와 앞의 `/`로만 된 것을 이름으로 본다. 플러그인의 `skills/` · `agents/`, 레포의 `.claude/skills` · `.claude/agents` · `.claude/commands`에서 찾는다. 없으면 ⚠️다
- **5 로드량**: 상시 로드량 · 장부 바이트 · 줄 수는 글대로다. ≈10KB는 10,240바이트로 본다. 숫자는 통과해도 적는다. 임계 줄 수는 훅 파일에서 읽고, 못 읽으면 `확인 못 함`이다. 플러그인 상시 로드량은 `claude plugin details claude-harness`의 `Always-on` 값과 구성 요소 표에서 읽는다. 180토큰을 넘긴 구성 요소는 큰 순으로 `알림`에 싣는다. 대상 레포가 고칠 것이 아니라서 ⚠️로 세지 않는다. 하네스 레포(`plugins/claude-harness/`가 있는 레포)에서만 ⚠️다. 출력 꼴이 다르면 `확인 못 함`이다
- **6 되풀이 줄**: `.claude/observations.md`가 없으면 `알림` 「아직 안 셌다」다. 있으면 「열린 것」 표에서 횟수가 2 이상인 줄을 `알림`의 `detail`에 싣는다. 승격할지는 모델이 본다. 스크립트는 문턱을 판정하지 않는다
- **12 문서 구조**: 글대로다. `gh`를 못 쓰거나 원격이 없으면 그 줄만 `확인 못 함`이다. `docs/system`이 없으면 ADR 번호 · 날짜 줄은 내지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`)
- 하네스를 깐 임시 레포에서 링크 · 백틱 경로 · 라우팅 표의 이름 · references의 트리거를 하나씩 깨뜨리면 그 자리(`파일:줄`)가 나오고, 되돌리면 그 줄이 없어진다
- 틀에서 그대로 깐 글만 있는 임시 레포에서 2번과 4번에 ⚠️ · 🔴가 없다
- 이 레포에서 돌린 전체가 60초 안에 끝난다. 구현 세션은 이 레포의 출력과 줄마다의 판단을 같이 보낸다

## 검증 절차

1. 검증 세션이 임시 레포에서 하나씩 깨뜨리고 되돌린다. 이 레포의 ⚠️ · 🔴는 원문을 열어 맞는지 본다
2. 결과는 검증 세션이 `phases/doctor-script/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 금지
- 이 레포의 ⚠️를 없애려고 다른 파일을 고치지 않는다
- 플러그인 스크립트가 개발 쪽 파일을 불러오지 않는다
- `~/.claude` 아래(대화 기록 · 설정)를 읽지 않는다. 스킬이 시키는 플러그인 글은 예외다
