# Step 1: adr-prefix

브랜치 `jtwjs/kit-rules`.

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `.claude/rules/non-obvious-patterns.md`, `docs/kit-rules-2026-12-04/{PRD,ARCHITECTURE,ADR}.md`
- `hooks/tests/adr-prefix.sh` — 검사 테스트. 무엇을 잡고 무엇을 건너뛰는지 머리 주석에 있다. 고치지 않는다
- 이미 「하네스 레포」를 붙인 꼴: `plugins/claude-harness/templates/` 안의 `하네스 레포 ADR-` 19곳(예: `grep -rn '하네스 레포 ADR-' plugins/claude-harness/templates | head`)

## 의도

- 채우는 수용 조건: AC-1 · AC-7. AC-2 · AC-3은 테스트 커밋에서 이미 채웠다
- 이유: 깐 레포에는 하네스 레포 ADR이 없어서, 번호만 적힌 하네스 ADR은 그 레포의 ADR로 읽힌다

## 작업

1. 고칠 곳은 `plugins/claude-harness/skills/` 아래 22파일 78곳이다(테스트 커밋 기준). 파일마다 `grep -n 'ADR-[0-9]'`로 자리를 찾고, 「하네스 레포 」가 이미 붙은 자리는 건너뛴다. 검사 출력(`bash hooks/test.sh --since HEAD`의 `[adr-prefix]`)은 앞 3곳만 보이고, 0건이 되면 통과한다
   - conductor: `references/decisions.md` 11 · `references/seat.md` 9 · `references/dispatch.md` 9 · `references/doorbell.md` 6 · `SKILL.md` 2 · `scripts/tracks_status.py` 3
   - sdd: `references/design.md` 6 · `scripts/gate.py` 3 · `SKILL.md` 2 · `scripts/tests_pass.py` 2 · `scripts/tests_unchanged.py` 1 · `references/reflect.md` 1
   - harness-init: `references/renames.tsv` 6 · `SKILL.md` 4 · `scripts/seat_setup.py` 2 · `scripts/seat_check.py` 2
   - harness-gaps: `SKILL.md` 3 · `scripts/gaps.py` 1
   - 그 밖: `pr-write/SKILL.md` 2 · `sdd-review/SKILL.md` 1 · `sdd-plan/SKILL.md` 1 · `explain/scripts/learn_path.py` 1
2. 번호마다 바로 앞에 「하네스 레포 」(뒤 공백 포함)를 붙인다. 한 줄에 번호가 둘이면 둘 다 붙인다(ADR D7 「번호마다」)
   - `ADR-022 D6 3번 · ADR-023 R1` → `하네스 레포 ADR-022 D6 3번 · 하네스 레포 ADR-023 R1`
   - 이미 「하네스 ADR」이라고 쓴 자리는 「하네스 레포 ADR」이 되게 「레포 」만 넣는다
3. 뜻 · 다른 글자는 바꾸지 않는다. 문장을 다듬지 않는다
4. 바꾸는 자리는 주석 · 독스트링 · `--help` 설명 문자열 · 에이전트가 읽는 표(`harness-init/references/renames.tsv`)뿐이다. 코드 로직 · 패턴 문자열은 해당 없다(검증 세션이 22파일을 확인함)
5. 스킬 `SKILL.md`의 frontmatter `description:` 줄은 고치지 않는다(상시 비용). 지금 78곳 중 `description:` 줄은 없다
6. 백틱 안 예시(`sdd-review/SKILL.md` · `sdd/references/design.md`의 예시)와 「트랙, ADR-026」은 고치지 않는다. 검사가 건너뛰는 자리다
7. 파일 몇 개씩 묶어 커밋한다. 커밋 메시지는 파일로 써서 `git commit -F`로 쓴다

## Acceptance Criteria

- 고친 Python 파일마다 `python3 -B -c 'import ast,sys; ast.parse(open(sys.argv[1], encoding="utf-8").read())' <파일>`이 통과한다
- 구현 세션은 전체 테스트를 돌리지 않는다. 커밋 전에 `bash hooks/test.sh --since HEAD`(`verify.$step.test`)를 돌린다. 스킬이 바뀌면 표가 `@docs` 묶음을 고른다
- `verify.typecheck` · `verify.build`는 설정에 없다
- 엣지 5축(테스트 이름은 `hooks/tests/adr-prefix.sh`의 판정 이름):
  - 빈 값 · 경계: `AC-3 붙은 번호 · 백틱 예시 · 「트랙, ADR-026」은 통과한다`
  - 비정상 입력: `AC-2 번호만 적은 줄을 파일:줄로 한 건 잡는다`
  - 실패 경로: 해당 없음: 검사가 돌지 못하면 AC-1 판정이 실패로 센다. 「필요한 테스트」에 맞는 따로 된 테스트가 없다
  - 상태 전이: 해당 없음: 상태가 없는 글자 검사다
  - 동시성: 해당 없음: 파일을 읽기만 한다

## 검증 절차

1. 검증 세션이 `tests_unchanged.py <테스트 커밋 sha>`와 `tests_pass.py`를 차례로 돌린다
2. 검증 세션이 스킬 글 diff를 단어 단위로 보고, 더한 글자가 「하네스 레포 」(「하네스 ADR」 자리는 「레포 」)뿐인지, `description:` 줄 변경이 0인지 본다(AC-7)
3. 검사 실행 시간을 `time`으로 한 번 잰다(PRD 비기능)
4. 결과는 검증 세션이 `phases/kit-rules/index.json`에 적는다. 구현 세션은 적지 않는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정(`hooks/tests/**` · `hooks/test.sh` · `hooks/test-map.tsv`) 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- 훅(`plugins/claude-harness/hooks/`) · 플러그인 `docs/` · `scripts/`의 ADR 번호는 고치지 않는다(비목표)
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 공개 레포이므로 커밋하기 전에 더한 줄에서 사람 이름 · 실제 경로 · 비공개 폴더의 내용을 찾아서 뺀다
