# Step 1: skill-texts

`tdd: false`: 이 레포에는 테스트를 새로 쓰지 않는다(ADR-072).

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/rul-2026-12-20/PRD.md: 「수용 조건」의 AC-15 · AC-16
- docs/plans/rul-2026-12-20/ADR.md: D10(규칙 후보) · D13(옛 코드)
- `plugins/claude-harness/skills/sdd/references/reflect.md` §2: 규칙 후보를 적는 법. 이 글이 정본이고 이미 고쳐져 있다
- 아래 「작업」의 파일들

## 의도

- 채우는 수용 조건: AC-15(기계가 재는 규칙과 뜻을 읽는 규칙을 가른다) · AC-16의 `sdd-plan` 줄
- 까닭: 뜻을 읽는 규칙까지 「0건」을 요구하면 규칙 하나가 큰 PR이 되고, 셀 수 없는 수를 지어내게 된다. 규칙 후보는 PR 글에 남고 잊혔다(적힌 PR 4개 중 규칙이 된 것 0개)

## 작업

경로는 `plugins/claude-harness/` 아래다. 문장은 짧게, 쉬운 말로, em dash 없이 쓴다.

### 1. 옛 코드 정리

뜻은 넷이다. 아래 네 곳이 같은 말을 하게 한다.

- 기계가 재는 규칙(린트 · 테스트 · 컴파일러가 어김을 세는 것): 같은 PR에서 새 어김을 먼저 막고, 기존 어김을 고쳐 0건 출력까지 한다
- 뜻을 읽어야 아는 규칙(글로만 된 규칙): 옛 코드를 같은 PR에서 고치지 않는다. 백로그(지휘가 내는 급하지 않은 이슈)에 규칙 이름과 걸리는 경로를 적는다. 어긴 건수를 세지 않는다. 읽는 사람마다 수가 다르다
- 옛 코드는 그 파일을 고치는 작업이 `rule-judge`의 판정을 받을 때 같이 고친다
- 기계가 재는데 소유 경로 밖이라 0건을 못 만들면 지금처럼 지휘가 판정한다

고칠 곳

- `skills/conductor/references/dispatch.md` 「새 규칙 → 기존 코드 정리」 절 전체. 1번의 지시문 한 줄 · 2번의 보고 처리 · 3번. 「(하네스 레포 ADR-010)」 옆에 ADR-078 D13을 더한다
- 같은 파일 §6 표의 「승인 — 새 규칙 위반 정리만」 행: 기계가 재는 규칙에만 쓴다
- `templates/.claude/references/track-brief.md` 「금지」의 새 규칙 줄
- 같은 파일 「판정 재료」 4번: 기계가 재는 규칙은 남은 어김 수, 뜻을 읽는 규칙은 이름과 걸리는 경로만

### 2. 규칙 후보

- `skills/sdd/references/ship.md` 「마무리 멈춤」의 회고 초안: 「규칙 후보의 diff와 이유」를 후보 줄과 넣을 파일로 바꾼다
- 같은 파일의 「REFLECT 산출물」 줄: 「규칙 한 줄」을 바꾼다. 나눔 모드는 규칙 파일을 고치지 않고 후보 줄만 남긴다. 장부는 지금처럼 같은 PR에서 고친다
- `skills/sdd/SKILL.md` 단계 표의 ④ REFLECT 행: 「규칙 diff」를 「규칙 후보」로
- `skills/sdd/references/flow.md`의 「회고 | 규칙 한 줄」 행: 규칙 후보로. 읽는 쪽은 지휘(모아서 규칙 PR 하나), 혼자면 마무리에서 사용자
- `skills/conductor/references/decisions.md`: 「트랙이 머지」의 조건 「규칙 diff 없음」은 머지 가드의 조건이라 그대로 둔다. 그 아래에 한 항목을 더한다: 규칙 후보 모으기. 큰 작업이 끝날 때 지휘가 `harness-gaps` 「8. 규칙 후보 모으기」대로 모아 사용자에게 줄마다 묻는다. 받은 줄은 따로 연 세션이 규칙 PR 하나로 낸다. 허락은 사용자가 그 세션에 직접 쓴다. 지휘가 전한 말은 허락이 아니다
- 작업이 끝날 때 지휘가 읽는 `skills/conductor/references/session-end.md`에 맞는 자리가 있으면 위 항목을 가리키는 한 줄을 더한다. 맞는 자리가 없으면 두지 않고 끝 메시지에 적는다

### 3. `skills/harness-gaps/SKILL.md`

지금은 되풀이만 센다. 「## 8. 규칙 후보 모으기」를 §7 뒤, 「출력」 앞에 더한다. 절 번호를 바꾸지 않는다(다른 글이 §7을 가리킨다). §1의 「4종만 본다」는 세는 일에 대한 말이라 그대로다. 이 절은 세지 않고 모은다.

절에 쓸 것

- 때: 지휘가 있으면 큰 작업 하나가 끝날 때 지휘가 돈다. 혼자면 `/harness-gaps`를 부를 때 같이 돈다
- 찾기: 머지된 PR 본문에서 `규칙 후보:`로 시작하는 줄(앞에 목록 표시가 붙어도 된다). `gh pr list --state merged --limit 100 --json number,mergedAt,body`로 받는다. 표 안의 설명과 「없음」은 뺀다. GitHub을 안 쓰면 `.claude/observations.md`의 같은 꼴 줄을 본다. 본 PR의 수와 가장 오래된 날을 같이 낸다. 받은 수가 상한과 같으면 더 있을 수 있다고 적는다
- 거르기: `.claude/rules/`에 같은 뜻의 규칙이 이미 있으면 빼고 그 규칙을 적는다. `observations.md` 「닫힌 것」에 「버림」으로 적힌 것은 다시 묻지 않는다. 여러 PR에 같은 뜻이 있으면 하나로 합치고 PR 번호를 모두 적는다
- 자리 정하기: §4의 위계를 위에서부터 본다. 장치로 막을 수 있으면 장치를 제안한다. 글로 두면 걸리는 코드가 정해져 있는지 보고 `paths:`가 있는 규칙 파일을 먼저 고른다. 아니면 `non-obvious-patterns.md`다. 꼴은 `.claude/rules/rule-writing.md`(없으면 템플릿의 같은 파일)를 따른다
- 문턱: 후보는 실제로 겪은 일 한 번으로 묻는다. 횟수 문턱은 되풀이에만 걸리고 정본은 `promotion.md`다. 숫자를 옮겨 적지 않는다
- 묻기: 후보마다 따로 고르게 한다. 겪은 일 · 들어갈 파일 · 바뀔 글 · 추천과 이유를 보인다
- 적기: 이 스킬은 규칙 파일을 고치지 않는다. 사용자가 받은 줄은 규칙 PR 하나로 낸다. 버린 줄은 `observations.md` 「닫힌 것」에 이유와 같이 적는다

같이 고칠 것

- 머리의 `description`: 규칙 후보를 모은다는 말을 짧게 더한다. 사람만 부르는 스킬이라 길이를 크게 늘리지 않는다
- 「6. 언제 도나」: 「큰 작업이 끝날 때」 한 줄
- 「출력」: 모은 후보는 승격 제안과 따로 낸다

### 4. 나머지 글

- `skills/sdd-plan/SKILL.md` §3에 한 줄: 다른 레포의 파일을 고치는 step은 만들지 않고 그 레포의 작업 폴더에서 연 세션에 맡긴다. 안 그러면 작업 폴더 경계 훅(`worktree-guard`)에서 막혀 일을 다시 나눈다. 지휘가 있으면 지휘에 요청한다
- `skills/conductor/references/seat.md`: 설정 예시에 `"todos": "<할 일 노트 폴더 패턴>"`을 더하고, `secondBrain` 설명 목록에 한 줄을 더한다: 할 일 노트를 찾을 폴더 패턴이다(세컨드브레인 기준 상대 경로). 상태판이 이 안에서 작업 제목과 같은 이름의 노트를 찾아 진행 표시를 읽는다. 없으면 전체에서 찾는다. 절대 경로나 `..`가 들면 노트를 찾지 않는다. 동작은 하네스 레포 `dotfiles/herdr/seat/seat.py`의 `conductor_conf` · `TodoNotes`로 확인하고 쓴다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- 아래 grep을 돌려 남은 줄마다 까닭을 끝 메시지에 싣는다. 기계와 뜻을 가르지 않은 줄이 0건이어야 한다

```bash
grep -rnE '0건|기존 위반|남은 위반|위반 목록|새 규칙 위반' plugins/claude-harness/skills plugins/claude-harness/templates plugins/claude-harness/agents
grep -rnE '규칙 diff|규칙 한 줄|후보의 diff' plugins/claude-harness/skills plugins/claude-harness/templates
```

- `harness-gaps/SKILL.md`에 승격 횟수 숫자가 새로 들어가지 않았다
- 절 이름과 번호를 가리키는 글이 깨지지 않았다: `grep -rn 'harness-gaps' plugins/claude-harness`로 §를 가리키는 줄을 본다

## 검증 절차

1. 검증 세션이 바뀐 글을 옛 글과 나란히 보고 grep을 다시 돌린다
2. 검증 세션이 `index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 새로 쓰기 금지
- 템플릿 규칙(`templates/.claude/rules/` · `templates/stacks/**/rules/`) · `templates/CLAUDE.md.tmpl` · 장부 틀 · 이 레포의 `.claude/rules/` · `CLAUDE.md`를 고치지 않는다. step 2에서 검증 세션이 한다
- 버전 파일을 고치지 않는다(step 2)
- 머지 가드의 조건과 그 설명(`규칙 diff 없음` · `규칙 파일 변경 0`)의 뜻을 바꾸지 않는다
- 쌓기만 하는 기록(로그 · 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- 공개 레포다. 사람 이름 · 홈 절대 경로 · 회사 식별자 · 실제 지휘 설정 값을 쓰지 않는다
