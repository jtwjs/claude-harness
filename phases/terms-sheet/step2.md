# Step 2: writing-standards

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pmt-handoff-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-20
- docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md: 「코드 지도」의 「셋째 PR」 표 · 「낱말 한 장과 작성 기준」
- docs/plans/pmt-handoff-2026-12-23/ADR.md: 「플러그인 낱말은 한 장에 모으고 작성 기준을 한 곳에 둔다」의 결정과 그 아래 「풀이를 세는 꼴」 줄
- plugins/claude-harness/docs/principles/write-for-agents.md · build-the-lever.md · subtract-before-you-add.md (통째로)

## 의도

- 채우는 수용 조건: AC-20(지시문을 쓰는 절차 글이 작성 기준 글을 부른다. 이 줄은 `plugins/claude-harness/skills/conductor/references/dispatch.md`에 이미 있다. 이 step은 그 줄에 낱말 장을 더한다)과 설계서 「10. 상세 설계」 셋째의 원칙 글 세 곳. 쓰는 기준이 한 곳에 있어야 다음 PR(사례가 기준을 대신하는 곳 고치기)이 기댈 수 있다
- `tdd: false` — 이 레포는 테스트를 두지 않는다(하네스 레포 ADR-072)

## 작업

규칙 글이라 새 글자를 줄째로 준다. 아래 글자 그대로 넣고, 뜻을 바꿔 쓰지 않는다. 글자가 이상하면 고치지 말고 검증 세션에 묻는다.

1. `plugins/claude-harness/docs/principles/write-for-agents.md`: 번호 목록의 5번 줄 바로 뒤, 「## 맡길 때 세 칸」 앞에 아래 여섯 줄을 더한다. 1 ~ 5번은 건드리지 않는다

```
6. **센 말 대신 자리를 고친다.** 「반드시」 · 「절대」 · 굵은 글씨를 더해도 안 따르는 지시는 필요한 순간에 안 읽히는 자리에 있다. 그 지시를 쓰는 순간에 읽는 줄(호출 직전의 줄 · 그 단계의 첫 줄)로 옮긴다. 센 말을 쌓으면 모든 줄이 세져서 어느 줄도 앞서지 않는다.
7. **지시에는 이유를 붙인다.** 이유는 어기면 생기는 일 한 문장이다. 이유가 없으면 글이 정하지 않은 경우를 만났을 때 에이전트가 지시의 글자만 따르거나 지시를 버린다.
8. **원문을 줄이지 않고 경로로 가리킨다.** 받는 쪽이 읽어야 할 글은 요약해 옮기지 않고 파일 경로와 절 이름을 준다. 요약은 조건과 예외를 떨어뜨리고, 받는 쪽은 무엇이 빠졌는지 모른다.
9. **예시 대신 판단 기준을 쓴다.** 무엇이 맞고 틀린지 가르는 기준을 문장으로 쓴다. 예시가 기준을 대신하면 에이전트가 예시의 겉모양을 따라 하고, 예시에 없는 경우를 가르지 못한다. 기준을 쓴 뒤에 붙이는 예시는 둘 수 있다.
10. **낱말은 이름만 쓰고 뜻은 낱말 장을 가리킨다.** 플러그인 낱말의 뜻은 `${CLAUDE_PLUGIN_ROOT}/docs/terms.md`에만 둔다. 글마다 풀이를 두면 풀이가 서로 달라진다. 여는 파일의 경로와, 갈래를 적은 조건(「혼자면 사용자」)은 풀이가 아니라 그대로 쓴다.
11. **풀이를 지운 자리에 다시 풀어 쓰지 않는다.** 낱말 장으로 옮긴 풀이를 글을 고치다 다시 적지 않는다. 뜻이 모자라면 낱말 장의 그 줄을 고친다. 안 그러면 한 곳에 모은 풀이가 다시 흩어진다.
```

2. `plugins/claude-harness/docs/principles/build-the-lever.md` 「교훈은 글 대신 구조로」 절

- 지금 글자: `- 판단이 필요해 구조로 옮길 수 없으면 지시를 더 눈에 띄는 자리에 두고 실패 예시를 하나 붙인다.`
- 새 글자: `- 판단이 필요해 구조로 옮길 수 없으면 지시를 더 눈에 띄는 자리에 둔다. 실패 예시는 지침을 고쳐도 안 잡힐 때만 하나 붙인다.`
- 그 줄 바로 앞에 한 줄을 더한다: `- **에이전트가 되풀이해 틀리는 일은 스크립트로 옮긴다.** 지시를 더 쓰지 않는다. 지시는 읽는 쪽마다 다르게 따르고, 스크립트는 같은 입력에 같은 결과를 낸다.`

3. `plugins/claude-harness/docs/principles/subtract-before-you-add.md`: 「새 내용이 없는 참조는 지운다」 줄 바로 뒤에 한 줄을 더한다

```
- **지우기 전에 부르는 곳을 찾는다.** 부르는 곳이 없으면 옮기다 만 것인지 쓸 까닭이 없는 것인지 가른다. 옮기다 만 것은 지우지 않고 마저 옮기거나 후보로 보고한다. 안 그러면 반쯤 옮긴 일의 남은 절반을 지운다.
```

4. `plugins/claude-harness/skills/conductor/references/dispatch.md` 「5. 트랙 지시문」

- 지금 글자: ``- 지시문의 글은 `${CLAUDE_PLUGIN_ROOT}/docs/principles/write-for-agents.md`를 따라 쓴다``
- 새 글자: ``- 지시문의 글은 `${CLAUDE_PLUGIN_ROOT}/docs/principles/write-for-agents.md`를 따라 쓴다. 플러그인 낱말은 이름만 쓰고, 뜻은 `${CLAUDE_PLUGIN_ROOT}/docs/terms.md`에서 확인한다``

5. `plugins/claude-harness/docs/track-common.md`: 제목 줄(`# 트랙 공통 글`) 바로 아래, 「## 완료 조건」 앞에 한 줄을 더한다(앞뒤 빈 줄)

```
이 글과 지시문에 나오는 플러그인 낱말(지휘 · 트랙 · 검증 세션 등)의 뜻은 `${CLAUDE_PLUGIN_ROOT}/docs/terms.md`에 있다. 모르는 낱말이 나오면 그 장을 연다.
```

- `plugins/claude-harness/docs/principles/INDEX.md`는 고치지 않는다(원칙의 이름과 부를 때가 그대로다)
- 하네스 레포 `scripts/hook-scenes.py`가 공통 글의 한 줄을 닻으로 찾는다. 그 줄(「- 위 조건을 하나라도 못 채운 PR은 트랙이 머지하지 않는다」)은 건드리지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `python3 scripts/hook-scenes.py` 의 끝 줄에 「어긋남 0」이 있다
- `grep -c '^[0-9]*\. \*\*' plugins/claude-harness/docs/principles/write-for-agents.md` 가 11이다(고치기 전 5)
- `grep -c 'terms.md' plugins/claude-harness/skills/conductor/references/dispatch.md plugins/claude-harness/docs/track-common.md plugins/claude-harness/docs/principles/write-for-agents.md` 가 파일마다 1이다
- `grep -c '실패 예시를 하나 붙인다' plugins/claude-harness/docs/principles/build-the-lever.md` 가 0이다
- `git diff --numstat` 의 둘째 열(지운 줄)이 `build-the-lever.md` 1 · `dispatch.md` 1이고 나머지 세 파일은 0이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 이 레포에는 테스트가 없다(`tdd: false`, 사유: 하네스 레포 ADR-072).
2. 결과는 검증 세션이 `phases/terms-sheet/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지휘 자리나 세컨드브레인의 내용을 쓰지 않는다.
