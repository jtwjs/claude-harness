# Step 7: doc-alignments

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/conductor/references/decisions.md 「2. 계약 변경 흐름」 (절 전체)
- plugins/claude-harness/skills/sdd/references/plan.md 「2. 범위」의 세 단계 표와 그 아래 줄
- plugins/claude-harness/docs/worktrees.md 「phase 워크트리를 지울 조건」과 그 위 세 줄
- plugins/claude-harness/skills/sdd/references/implement.md 「병렬 갈래」
- plugins/claude-harness/skills/conductor/references/session-end.md 「작업의 끝」
- plugins/claude-harness/skills/conductor/references/seat.md (브랜치 이름 줄)

## 의도

- 앞 PR들의 규칙 감사와 글 시험이 낸 것 넷을 맞춘다. 새 규칙을 만들지 않는다. 이미 다른 글에 있는 말을 빠진 자리에 잇는다
- 정함: 지휘 · 2026-12-24(넷째 PR에 같은 step으로 넣는다)
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072)

## 작업

1. `decisions.md` 「2. 계약 변경 흐름」의 「한 세션이 둘 다 맡고 쓰는 다른 트랙이 없으면 그 세션이 같은 PR에서 고친다」: 이 줄만 읽으면 구현 둘이 나란히 도는 중에도 멈추지 않고 고친다. `plan.md`는 「나란히 도는 중에 계약을 바꿔야 하면 … 멈추고 … 지휘가 이어 갈 차례를 정한다」고 한다. 앞 줄에 「나란히 도는 중이면 먼저 `plan.md`의 그 줄대로 멈춘다」는 말을 잇는다. `plan.md`의 문장을 옮겨 적지 않고 가리킨다
2. 같은 절 「계약 먼저」의 조건(「계약을 만드는 쪽과 쓰는 쪽을 다른 트랙이 맡은 기능이면」): 한 트랙이 계약을 만들고 쓰면서 다른 트랙도 그 계약을 쓰는 경우가 글자로 갈린다. `plan.md`는 「그 계약을 쓰는 다른 트랙이 있으면 스펙 phase를 두지 않고, 계약 PR이 머지된 뒤 FE · BE를 나란히 시작한다」고 한다. 조건을 「그 계약을 쓰는 다른 트랙이 하나라도 있으면」의 뜻으로 맞추고, 그때 「쓰는 쪽」은 그 다른 트랙과 만드는 트랙의 FE phase 둘 다라는 것을 한 마디로 적는다
3. 상태 파일의 폴더 이름: 한 장은 `phases/<phase>/index.json`, `implement.md`는 `phases/{task}/index.json`이라 같은 파일인지 글만 봐서는 모른다. 한 장의 그 줄에 같은 파일이라는 한 마디를 잇는다(`implement.md`의 표기는 `sdd` 글 전체가 쓰는 것이라 그대로 둔다)
4. phase 워크트리를 지울 조건을 보는 명령: 한 장의 조건 셋에는 무엇으로 보는지가 없다. step 2가 현황 스크립트의 「지울 목록」을 이 조건 셋으로 만든다. 조건 아래에 「현황 스크립트의 지울 목록에 나온 phase 워크트리가 이 셋을 채운 것이다」와 그 명령을 가리키는 한 줄을 잇는다. 명령의 글자는 `progress.md`에 있는 것과 같게 쓴다. step 2가 끝난 뒤에 한다
5. 남은 옛 표기: `grep -rn 'feature/<트랙>' plugins/claude-harness/` 로 찾는다. step 2가 고치는 두 곳(`progress.md` · `tracks_status.py`) 말고 `seat.md`의 한 줄이 남는다. 한 장의 이름 규칙(역할 워크트리의 브랜치)과 어긋나는지 맞대 보고, 어긋나면 한 장을 가리키게 고친다. 어긋나지 않으면 고치지 않고 끝 메시지에 까닭을 적는다
6. `seat.md`에서 현황이 브랜치로만 역할을 묶는다고 적은 줄: step 2로 현황이 폴더 이름(`<레포>-<역할>`)도 보게 됐다. 그 말을 한 마디로 잇는다
- 줄을 옮기거나 합치지 않는다. 더하는 말은 줄마다 한 마디다. 넷 가운데 글이 이미 그 말을 하고 있는 것이 있으면 고치지 않고 끝 메시지에 줄 번호를 적는다
- 고친 줄마다 옛 글과 새 글을 끝 메시지에 나란히 적는다(검증 세션이 새 맥락 리뷰에 넘긴다)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포에는 타입 검사 · 빌드 명령이 없다)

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
