# Step 2: skill-texts-and-version

`tdd: false`. 사유: ADR-072(이 레포는 테스트를 두지 않는다). 글과 버전 숫자만 바뀐다.

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/rul-2026-12-20/PRD.md: 「무엇을」 · 「수용 조건」의 AC-2 · AC-3 · AC-4
- docs/plans/rul-2026-12-20/ARCHITECTURE.md: 「불변 규칙」의 R-5 · R-8 · 「상세 설계」의 「까는 목록」
- docs/plans/rul-2026-12-20/ADR.md: D10 · D14 · D15
- 고칠 파일: 아래 「작업」의 경로

## 의도

- 채우는 수용 조건: AC-3(회고 쪽) · AC-4 · AC-2(까는 목록 쪽). 새 늘 켜진 규칙은 「규칙은 사용자가 시킬 때만 고친다」고 말한다. 스킬 글이 규칙 파일에 바로 적으라고 하면 서로 부딪친다

## 작업

경로 앞의 `plugins/claude-harness/`는 줄였다.

1. `skills/sdd/references/reflect.md`
   - 「흘린 것」의 한 줄로 두기로 한 갈래: 규칙 파일에 직접 적지 않고 회고에 `규칙 후보: <문장> · 이유: <한 문장>` 한 줄로 적는다. 혼자 도는 세션이면 마무리에서 사용자가 승인한 것만 규칙 파일에 적는다. 나눔 모드는 후보로만 남기고 지휘가 모은다
   - 종착지를 고르는 판정(함정은 `non-obvious-patterns.md`, 길면 `references/`, CLAUDE.md는 CRITICAL과 링크만)은 남긴다. 후보 줄에 어디로 갈지 적는 데 쓴다
   - 「사고」 갈래: 장치로 막을 수 있으면 같은 PR에서 장치를 만든다는 것은 그대로다. 글로 둘 것은 위와 같이 후보로 적는다
   - 체크포인트 문단의 「규칙 diff」를 「규칙 후보」로 바꾼다. 장부를 같은 PR에서 고치는 예외는 그대로 둔다
   - GitHub을 안 쓰면 후보를 `.claude/observations.md`에 적는다
   - 회고 틀의 칸은 바꾸지 않는다. 후보 줄은 「다음 후보」 아래에 둔다
2. `skills/commit/SKILL.md` 「실행」: 커밋까지만 한다. push · PR은 사용자가 따로 시켰거나 그 일이 든 계획을 승인했을 때만 한다는 한 줄
3. `skills/harness-init/SKILL.md`
   - §4 기본 목록에 `.claude/rules/every-change.md`와 `.claude/rules/rule-writing.md` 줄을 더하고 개수를 맞춘다. 이미 있으면 덮지 않는다
   - §0 「템플릿 공통 규칙」 행의 기본 규칙 목록에 두 파일을 더한다
   - `paths:`를 꼭 단다는 글의 예외에 `every-change.md`를 더한다
   - 인터뷰 ⑨의 「`paths: []`로 두면 아무 데도 안 걸린다」를 고친다. 빈 `paths:`의 동작은 공식 문서에 없고, 늘 실린 것을 한 번 봤다. 경로가 안 정해지면 깔지 않는다는 지시는 그대로다
4. 규칙 파일에 바로 적으라고 하는 다른 두 곳을 후보로 적게 맞춘다: `skills/design-reconcile/SKILL.md`의 함정 줄, `hooks/cadence-reminder.sh`의 함정 안내에서 「한 줄 추가할 시점이다」. 훅은 글자만 바꾸고 조건은 안 바꾼다
5. 버전 0.97.0: `.claude-plugin/plugin.json`, 레포 루트의 `.claude-plugin/marketplace.json` · `.claude/harness.json`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `reflect.md`에서 `직접 적는다` · `그 PR에서`가 0건(grep)
- `harness-init` 기본 목록의 개수와 실제 줄 수가 같다
- 버전이 적힌 파일 셋의 값이 같다

## 검증 절차

1. 검증 세션이 위 명령을 돌리고 바뀐 글을 설계서와 견준다
2. 결과는 검증 세션이 `phases/rul-norms/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지
- 규칙 파일(`templates/**/rules/` · `templates/**/ledger/` · `*.tmpl` · `.claude/rules/` · `CLAUDE.md`)을 고치지 않는다. 새 규칙 파일 둘은 step 3이 만든다
- 승격 문턱 숫자를 옮겨 적지 않는다(R-8)
- `ship.md` · `sdd/SKILL.md` · `decisions.md`의 「규칙 diff」는 PR 7에서 고친다. 여기서 고치지 않는다
- `~/.claude` 아래를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
