# Step 3: strip-glosses

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pmt-handoff-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-19
- docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md: 「코드 지도」의 「셋째 PR」 표 · 「낱말 한 장과 작성 기준」
- docs/plans/pmt-handoff-2026-12-23/ADR.md: 「플러그인 낱말은 한 장에 모으고 작성 기준을 한 곳에 둔다」의 결정과 그 아래 「풀이를 세는 꼴」 줄
- plugins/claude-harness/docs/terms.md (step 1의 결과. 통째로)
- plugins/claude-harness/docs/principles/write-for-agents.md 10 · 11번

## 의도

- 채우는 수용 조건: AC-19(낱말 장에 올린 낱말의 풀이를 다른 글에서 빼고, 뺀 목록과 남긴 목록을 만든다). 풀이가 두 곳에 있으면 한쪽만 고쳐져 서로 달라진다
- step 1(낱말 장)이 끝나고, 검증 세션이 「낱말 장의 뜻이 확정됐다」고 알린 뒤에 시작한다. 그 전에는 시작하지 않는다. 낱말의 뜻은 사용자가 보고 정하고, 풀이를 뺀 뒤에 뜻이 바뀌면 뺀 곳을 다 다시 봐야 한다. 낱말 장에 올린 낱말만 본다
- `tdd: false` — 이 레포는 테스트를 두지 않는다(하네스 레포 ADR-072)

## 작업

- 볼 글: `plugins/claude-harness/skills/**/*.md` · `plugins/claude-harness/agents/*.md` · `plugins/claude-harness/docs/**/*.md`(낱말 장 자신과 `docs/principles/`는 뺀다). `plugins/claude-harness/templates/` 아래는 이 step에서 고치지 않는다(규칙 틀 · 장부 틀은 사용자의 허락이 따로 있어야 한다)
- 풀이의 뜻(지켰나 · 어겼나로 가른다): 낱말 장에 올린 낱말 바로 뒤 괄호나 그 낱말을 주어로 한 문장이 「그 낱말이 무엇인지」를 다시 적었으면 풀이다. 아래 둘은 풀이가 아니고 그대로 둔다
  - 여는 파일 경로나 이름을 적은 괄호: 괄호 안이 파일 경로 · 파일 이름 · 스킬 절 이름뿐이다
  - 조건을 적은 괄호: 괄호 안이 「~면 ~」 꼴로 갈래를 적었다(혼자일 때 누구에게 묻는지 등)
  - 그 밖에 「지휘는 ~한다」처럼 그 낱말이 하는 일을 시키는 보통 문장도 풀이가 아니다
- 찾는 법: 낱말마다 `grep -rn '<낱말>(' <볼 글>`로 괄호 꼴을 다 꺼내 한 줄씩 위 기준으로 가른다. 문장으로 뜻을 정의한 곳(「<낱말>은 …이다 · …를 말한다」 꼴)은 `grep -rnE '<낱말>(은|는|이란|란) '`의 결과를 눈으로 읽어 찾는다. 이 꼴은 대부분 보통 문장이라 기계로 세지 않는다
- 빼는 법: 풀이의 괄호(또는 정의 문장)만 지우고 낱말의 이름은 남긴다. 문장의 나머지 글자는 바꾸지 않는다. 한 줄에 풀이가 여럿이면 풀이마다 따로 가른다
- 남기는 것: 풀이를 빼면 그 글만 읽는 세션이 뜻을 모르게 되는 곳은 빼지 않는다. 판단 기준은 「그 글이 플러그인 밖 독자에게 처음 실리는 글인가」다. 스킬 · 에이전트 frontmatter의 `description`(낱말 장을 열 수 없는 자리에서 읽힌다)과, 낱말 장을 가리키는 길(공통 글 · 작성 기준)을 거치지 않고 바로 읽히는 글의 첫 풀이가 그렇다. 남긴 곳은 까닭을 적는다
- 목록 파일 `phases/terms-sheet/gloss-lists.md`를 쓴다(검증 세션이 PR 본문으로 옮긴다). 두 표다
  - 뺀 목록: `| 파일:줄 | 낱말 | 뺀 풀이(글자 그대로) | 뺀 뒤의 문장 |`
  - 남긴 목록: `| 파일:줄 | 낱말 | 남긴 풀이(글자 그대로) | 까닭 |`. 경로 괄호 · 조건 괄호는 이 목록에 넣지 않는다(풀이가 아니다). 대신 표 아래에 「경로 괄호 N곳 · 조건 괄호 N곳은 풀이가 아니라 두었다」 한 줄을 적는다
- 멈춤: 같은 낱말의 풀이 둘이 서로 다른 뜻이거나, 풀이가 낱말 장의 뜻과 다르면 그 줄을 빼지 않는다. 고르지도 않는다. 두 줄(파일과 줄 · 글자)을 검증 세션에 보고하고 그 낱말의 나머지를 계속한다. 어느 뜻이 맞는지는 사용자가 정한다
- 규칙 글(`plugins/claude-harness/skills/sdd/references/review.md` · `review-criteria.md` · `design.md` · `reflect.md` · `plugins/claude-harness/agents/*.md` · `plugins/claude-harness/skills/conductor/references/decisions.md`)에서 풀이를 빼는 줄은 지금 글자와 새 글자를 뺀 목록에 그대로 보인다(목록의 두 칸이 그 일을 한다)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `python3 scripts/hook-scenes.py` 의 끝 줄에 「어긋남 0」이 있다
- `phases/terms-sheet/gloss-lists.md` 가 있고 두 표가 있다
- 뺀 목록의 줄마다: 「뺀 풀이」 글자를 그 파일에서 `grep -cF` 하면 0이고, 「뺀 뒤의 문장」 글자를 `grep -cF` 하면 1 이상이다(검증 세션이 목록을 읽어 줄마다 돌린다)
- `git diff --numstat` 에서 이 step이 바꾼 파일마다 더한 줄 수와 지운 줄 수가 같다(줄을 지우거나 더하지 않고 줄 안의 풀이만 뺐다). 다르면 그 파일의 까닭이 구현 보고에 있다
- `git diff --name-only` 에 `plugins/claude-harness/templates/` 아래 파일이 없다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 이 레포에는 테스트가 없다(`tdd: false`, 사유: 하네스 레포 ADR-072).
2. 결과는 검증 세션이 `phases/terms-sheet/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지휘 자리나 세컨드브레인의 내용을 쓰지 않는다.
