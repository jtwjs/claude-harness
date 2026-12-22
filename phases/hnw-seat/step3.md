# Step 3: sdd-rule-lines

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/hnw-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-19
- docs/plans/hnw-2026-12-22/ARCHITECTURE.md: 「상세 설계」의 「규칙 후보 세 줄」
- plugins/claude-harness/skills/sdd/references/plan.md: 「3. Step 분해 원칙」의 「금지사항 명시」 · 「기준을 바꾸면 따로 적은 줄을 한 step에」
- plugins/claude-harness/skills/sdd/references/review.md: 「올리기 전 글 시험」의 `test-reader` 대상 줄

## 의도

- 채우는 수용 조건: AC-19 — 회고에서 고른 규칙 후보 셋이 sdd 글에 한 줄씩 들어간다
- `tdd: false` — 이 레포에는 테스트가 없다(하네스 레포 ADR-072). 장면의 실행 출력으로 확인한다.

## 작업

- 글만 고친다. 새 글자를 줄째로 적는다
- `plugins/claude-harness/skills/sdd/references/plan.md` — 「금지사항 명시」 줄 바로 아래에 한 줄을 더한다
  - 새 글자: `- **옛 이름 0줄을 재기 전에**: 옛 이름이 0줄인지 재는 명령을 쓰기 전에, 새 이름이 옛 이름을 품는지 먼저 본다. 품으면 새 이름 글자를 지우고 센다. 품은 채로 세면 0이 될 수 없어 판정 명령을 중간에 고치게 된다.`
- 같은 파일 — 「기준을 바꾸면 따로 적은 줄을 한 step에」 줄 바로 아래에 한 줄을 더한다
  - 새 글자: `- **칸 이름을 바꾸면 그 이름을 적은 글도 한 step에**: 승인 칸 · 표 칸의 이름을 바꾸는 step은 그 이름을 따로 적은 글을 레포 전체에서 찾아 같은 step에 넣는다. 정본만 바꾸면 다른 글이 없는 칸을 가리킨다.`
- `plugins/claude-harness/skills/sdd/references/review.md` — 「올리기 전 글 시험」의 두 줄을 바꾼다
  - 지금 ①(한 줄의 뒷부분): `대상은 부르는 세션이 고른다. 절차 글이 예로 드는 대상을 쓰고, 없으면 원격 없는 임시 레포를 쓴다. 절차 글과 대상만 임시 폴더에 복사해 넘긴다.`
  - 새 글자 ①: `대상은 부르는 세션이 고른다. 절차 글이 예로 드는 대상을 쓰고, 없으면 절차 글이 든 레포를 원격 없이 복제해 만든다. 다른 레포의 기록을 섞지 않는다. 가리키는 글이 대상에 없으면 막힘이 재료에서 나와 글의 빈칸과 못 가른다.`
  - 지금 ②(그 아래 들여 쓴 줄): `  - 임시 레포에는 그 절차 글이 다루는 파일의 가장 작은 꼴을 넣는다(예: 규칙 글 하나 · 에이전트 글 하나와 바꾼 커밋).`
  - 새 글자 ②: 이 줄을 지운다
  - 같은 절 위쪽의 `대상 쪽(test-reader가 따라 하는 곳): 원격 없는 임시 레포다.` 줄은 그대로 둔다(복제한 레포도 원격이 없다)
- 여기서 「규칙 글」은 기준 브랜치의 `.claude/harness.json` `review.docPaths`에 맞는 파일이다. 이 step에서는 `review.md`가 그것이고 `plan.md`는 절차 글이다
- 세 문장 밖의 줄은 고치지 않는다. 표 · 번호 · 다른 절의 글자를 다듬지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 문법만 본다)
- AC-19: 아래 세 글자가 각각 한 곳에만 있다 — `grep -c '새 이름이 옛 이름을 품는지' plugins/claude-harness/skills/sdd/references/plan.md` 1 · `grep -c '그 이름을 따로 적은 글을 레포 전체에서' plugins/claude-harness/skills/sdd/references/plan.md` 1 · `grep -c '절차 글이 든 레포를 원격 없이 복제' plugins/claude-harness/skills/sdd/references/review.md` 1
- `grep -c '가장 작은 꼴을 넣는다' plugins/claude-harness/skills/sdd/references/review.md` 가 0이다. 같은 글자가 다른 글에 남았는지 `grep -rn '가장 작은 꼴' plugins/`로 보고, 남은 곳을 검증 세션에 알린다(고치지 않는다)
- `git diff --numstat -- plugins/claude-harness/skills/sdd/references/` 의 합이 더한 줄 3 · 지운 줄 2 안이다(plan.md +2 · review.md +1 −2)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 문법 검사는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/hnw-2026-12-22/ARCHITECTURE.md`의 「불변 규칙」 · 「경계·의존 방향」, `docs/hook-authoring.md`의 기준 7줄.
3. 결과는 검증 세션이 `phases/hnw-seat/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step의 「작업」에 없는 훅 파일은 고치지 않는다. 다른 트랙이 기존 훅을 고치고 있다. 고쳐야 하면 멈추고 검증 세션에 알린다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 개인 기록의 글을 코드 · 주석 · 커밋에 쓰지 않는다.
