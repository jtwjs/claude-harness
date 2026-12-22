# Step 5: settings-and-pointers

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md (하네스 레포의 훅 작성 기준. 통째로. 훅을 고치기 전에 읽는다)
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pmt-handoff-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-10 · AC-22
- docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-7 · R-8 · 「코드 지도」의 「셋째 PR」 표 · 「통째 읽기 훅」
- docs/plans/pmt-handoff-2026-12-23/ADR.md: 「프롬프트 글은 기본으로 통째로 읽게 한다」
- .claude/rules/non-obvious-patterns.md 의 「명령이 하는 일로 막는 훅은」 · 「막거나 세는 규칙에 예외를 더하면」 · 「경로를 판정하는 가드에서」 줄

## 의도

- 채우는 것: 설계서 「8. 상황별 동작」의 「새로 깐 프로젝트」 줄(설정 틀에는 통째 읽기 키를 두지 않는다)과 끄는 값을 알리는 한 줄. 그리고 글 시험에서 짐작이 나온 자리(sdd 입구 글에 낱말 장으로 가는 길이 없다)를 메운다(지휘 추천)
- `tdd: false` — 이 레포는 테스트를 두지 않는다(하네스 레포 ADR-072)

## 작업

1. `plugins/claude-harness/templates/.claude/harness.json`의 `hooks` 묶음
- `"wholeRead": [],` 줄을 지운다(틀이 빈 목록을 깔지 않는다. 키가 없으면 기본 패턴으로 돈다)
- 같은 묶음의 `$comment`에서 `wholeRead`를 말하는 문장(「wholeRead: 레포 기준 패턴 목록 … 비었거나 없으면 훅이 지나간다.」)을 아래 글자로 바꾼다. `stopGate`를 말하는 뒤 문장은 그대로 둔다
  - 새 글자: `wholeRead: 프롬프트 글을 잘라 읽지 못하게 하는 훅(whole-read)의 설정이다. 키가 없거나 빈 목록이면 기본 자리(.claude/references/ 아래 글과 이 플러그인의 설치된 글)를 본다. 레포 기준 패턴 목록(예: [\"prompts/**\"])을 적으면 프로젝트 자리는 그 목록만 본다. 끄려면 false 를 적는다.`
- JSON이 그대로 읽혀야 한다
2. `plugins/claude-harness/skills/harness-init/SKILL.md`: 이 글에 `.claude/harness.json`의 훅 설정을 설명하는 자리가 있으면 그 자리에 한 줄을 더한다: ``- 프롬프트 글을 통째로 읽게 하는 훅(`whole-read`)은 설정 없이 켜져 있다. 끄려면 `.claude/harness.json`의 `hooks.wholeRead`에 `false`를 적는다``. 그런 자리가 없으면 이 글을 고치지 않고, 「자리 없음」과 찾아본 낱말을 끝 메시지에 적는다
3. `plugins/claude-harness/skills/harness-doctor/SKILL.md`: 고치지 않는다. 이 글은 통째 읽기 설정을 말하지 않는다(검증 세션이 찾아 0줄). 그래서 설정 값이 틀린 꼴이라 훅이 조용히 지나가는 것을 점검 스킬은 알려 주지 않는다. 이번에 고치지 않고 PR 본문의 다음 후보에 적는다(지휘). 설계는 「참조 글의 머리와 첫 절만 읽는다」 줄을 통째로 읽게 고치라고 했는데, 그 줄은 다른 작업에서 이미 없어졌다(검증 세션이 찾아 0줄). 이 글에 프롬프트 글의 일부만 읽으라는 줄이 새로 보이면 고치지 말고 그 줄을 끝 메시지에 적는다
4. `plugins/claude-harness/skills/sdd/SKILL.md`: 본문에서 나눔 모드 · 검증 세션 · 구현 세션을 처음 말하는 표(「세션 모드 — 나눔 / 하나」) 바로 위나 아래에 한 줄을 더한다(자리는 읽기 좋은 쪽으로 정하고 끝 메시지에 적는다)
  - 새 글자: ``플러그인 낱말(트랙 worktree · 세 장 · 설계 세트 등)의 뜻은 `${CLAUDE_PLUGIN_ROOT}/docs/terms.md`에 있다. 이 스킬의 참조 글에서 모르는 낱말이 나오면 그 장을 연다.``
- 옛 설명 찾기: `grep -rn '30KB\|비었거나 없으면 훅이 지나간다' plugins/claude-harness` 가 0줄인지 본다. 남은 줄이 있으면 같은 step에서 새 동작에 맞게 고치고 끝 메시지에 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `python3 -c "import json;d=json.load(open('plugins/claude-harness/templates/.claude/harness.json'));print('wholeRead' in d['hooks'])"` 가 `False`다
- `grep -rn '30KB\|비었거나 없으면 훅이 지나간다' plugins/claude-harness` 가 0줄이다
- `grep -c 'terms.md' plugins/claude-harness/skills/sdd/SKILL.md` 가 1이다
- 틀의 설정으로 만든 임시 레포에서 step 1의 AC-10 장면이 종료 2다

## 검증 절차

1. 검증 세션이 위 AC의 장면을 임시 폴더에서 다시 돌린다. 이 레포에는 테스트가 없다(`tdd: false`, 사유: 하네스 레포 ADR-072).
2. 결과는 검증 세션이 `phases/whole-read/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정 · 훅 기록)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 훅을 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG=<임시 파일>`을 주어 기록이 임시 파일로 가게 한다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지휘 자리나 세컨드브레인의 내용을 코드 · 주석 · 커밋에 쓰지 않는다.
- 새 테스트 파일을 만들지 않는다(하네스 레포 ADR-072). 장면은 임시 폴더에서 손으로 돌리고 출력을 끝 메시지에 싣는다.
- 훅은 명령을 실행하지 않는다. 입력의 글자와 파일의 있음 · 크기만 본다.
