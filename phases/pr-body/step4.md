# Step 4: reflect-line-and-kits-tag

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pr-body-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-13, AC-7 · 「결정」의 레포 밖 고칠 것 자리
- docs/plans/pr-body-2026-12-25/ARCHITECTURE.md: 「코드 지도」의 `reflect.md` 행과 `kits/README.md` 행
- plugins/claude-harness/skills/sdd/references/reflect.md 의 「전역 층 지적」 줄 (고칠 줄 하나)
- kits/README.md 14줄 (고칠 줄 하나)

## 의도

- 채우는 수용 조건: AC-13(회고 절차 글 쪽), AC-7(태그 쪽) — 「레포 밖 고칠 것」을 가리키는 줄을 새 틀의 자리에 맞추고, 손으로 받는 예시의 태그를 지금 나간 태그로 고친다

## 작업

고칠 파일은 둘이고, 파일마다 한 줄이다. tdd: false — 사유: 이 레포에는 테스트가 없다(하네스 레포 ADR-072).

### 1. `plugins/claude-harness/skills/sdd/references/reflect.md` 「전역 층 지적」 줄

규칙 글이라 새 글자를 줄째로 쓴다. 바꾸는 것은 한 구절이고, 그 줄의 나머지 문장은 글자 그대로 둔다.

- 지금: `PR 본문 「레포 밖 고칠 것」에 싣는다.`
- 새: `PR 본문의 접힌 「회고」 안에 `### 레포 밖 고칠 것` 제목으로 싣는다.`

판정 대상: 이 줄의 「전역 층 지적」은 지금과 같다(근거 층이 「전역 지침 · 메모리」인 지적). 뜻은 바꾸지 않고 싣는 자리만 적는다. 그 뒤 문장(「지휘가 받는다. 지휘가 없으면 …」 · 「그 지적을 규칙 파일로 옮길 때는 …」)은 한 글자도 고치지 않는다.

### 2. `kits/README.md` 14줄

- 지금: `kits-v0.8.0`
- 새: `kits-v0.9.0`

그 줄의 다른 글자와 다른 줄은 고치지 않는다.

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과 — 검증 세션이 판정한다
- `git diff --numstat <step 시작 sha>`가 두 파일이고 파일마다 더한 줄 1 · 지운 줄 1이다
- `grep -c 'kits-v0.8.0' kits/README.md`가 0이고 `grep -c 'kits-v0.9.0' kits/README.md`가 1이다
- `grep -nF '레포 밖 고칠 것' plugins/claude-harness/skills/sdd/references/reflect.md`의 줄이 접힌 「회고」 안의 `### 레포 밖 고칠 것`을 가리킨다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/plans/pr-body-2026-12-25/ARCHITECTURE.md`의 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/pr-body/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 금지: `kits/` 아래의 다른 파일을 고치지 않는다. 버전 파일 셋(`plugins/claude-harness/.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json` · `.claude/harness.json`)은 검증 세션이 이미 올렸다. 고치지 않는다
