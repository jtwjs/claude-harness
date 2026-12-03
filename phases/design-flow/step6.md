# Step 6: review-fixes

## 읽어야 할 파일

- 루트 `CLAUDE.md` 「구조」 절의 의존 방향 문단(플러그인 글에서 개발 쪽 파일을 가리킬 때는 앞에 「하네스 레포」를 붙인다)
- `docs/design-flow-2026-12-02/ADR.md` ADR-031 「결정」 4(못 열면 지휘가 연다) · 7(역할 effort)
- 고칠 파일: `plugins/claude-harness/skills/sdd/SKILL.md` · `plugins/claude-harness/skills/conductor/references/dispatch.md` · `plugins/claude-harness/skills/conductor/references/seat.md`

## 의도

- 채우는 수용 조건: AC-4, AC-5(REVIEW 1회차 🟡 두 건)
- 이유 1: effort 값을 찾는 자리가 「ADR-031」만 가리키면, 지휘가 맡는 다른 레포에서 그 레포의 같은 번호 ADR을 읽어 엉뚱한 값을 쓸 수 있다. 하네스 레포의 ADR이라고 밝히면 못 찾을 때 「불분명하면 묻는다」로 간다.
- 이유 2: ADR-031 결정 4(검증 세션이 구현 세션을 못 열면 지휘가 연다)가 `sdd`에는 있고 지휘가 읽는 `dispatch.md`에는 없다. 다음 트랙 첫 실측에서 지휘가 이 보고를 받는다.
- `tdd: false`: 글만 바뀐다.

## 작업

평범한 문장으로 쓴다. 아래 네 자리만 고친다. 다른 ADR 번호 참조는 건드리지 않는다.

1. `sdd/SKILL.md` 「구현 세션 열기」의 기본 명령 안 `<ADR-031의 구현 값>` → `<하네스 레포 ADR-031의 구현 값>`.
2. `conductor/references/dispatch.md` `--effort` 불렛의 「값은 ADR-031(역할 effort)에서 읽고」 → 「값은 하네스 레포 ADR-031(역할 effort)에서 읽고」.
3. `conductor/references/seat.md` 세션 종류 표 검증 · 구현 행의 「effort는 ADR-031 검증 값」 · 「effort는 ADR-031 구현 값」 → 「effort는 하네스 레포 ADR-031 검증 값」 · 「… 구현 값」.
4. `conductor/references/dispatch.md` 「트랙 세션 열기」 첫 문단(「지휘는 창구 세션만 연다. …」) 끝에 한 문장을 더한다: 「검증 세션이 구현 세션을 못 열었다고 보고하면(`sdd` 「구현 세션 열기」) 지휘가 지시문의 같은 명령으로 대신 연다. 이때도 연락은 검증 세션하고만 한다」.

## Acceptance Criteria

- `bash hooks/test.sh --since <브랜치 시작점>` 통과
- `grep -rn '하네스 레포 ADR-031' plugins/` 4건(위 1~3)
- `grep -n '대신 연다' plugins/claude-harness/skills/conductor/references/dispatch.md` 1건

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. 결과는 검증 세션이 판정 스크립트 뒤 `phases/design-flow/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(`docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 레포에 사람 이름 · 실제 홈 경로를 쓰지 않는다.
- 멈춤 조건: 문서에 없는 설계 결정이 필요하면 멈추고 이유를 검증 세션에 보낸다.
