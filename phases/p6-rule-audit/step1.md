# Step 1: gaps-ask-card

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/p6-structure-rules-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-7
- docs/plans/p6-structure-rules-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-3 · R-5 · 「상세 설계」의 「나. 규칙의 승인과 감사」
- plugins/claude-harness/skills/harness-gaps/SKILL.md: 「8. 규칙 후보 모으기」 절 전체
- plugins/claude-harness/skills/sdd/references/ship.md: 「마무리 멈춤」 줄
- plugins/claude-harness/docs/principles/write-for-agents.md (스킬 글을 고칠 때의 작성 기준)

## 의도

- 채우는 수용 조건: AC-7 — 규칙 후보를 물을 때 반례 · 생긴 까닭 · 일어난 횟수를 같이 보이게 한다
- tdd: false — 이 레포에는 테스트가 없다(하네스 레포 ADR-072)

## 작업

1. `plugins/claude-harness/skills/harness-gaps/SKILL.md` 「8. 규칙 후보 모으기」의 4번 「묻기」 줄을 아래 글로 바꾼다. 「추천은 …」으로 시작하는 뒤 문장 둘은 지금 글자 그대로 둔다.

   지금: `4. **묻기**: 후보마다 따로 고르게 한다. 겪은 일 · 들어갈 파일 · 바뀔 글 · 추천과 이유를 보인다. 추천은 … 적는다`

   새 글:

   ```markdown
   4. **묻기**: 후보마다 따로 고르게 한다. 아래 일곱 칸을 보인다. 추천은 (지금 글자 그대로) 적는다
      - 겪은 일 · 들어갈 파일 · 바뀔 글 · 추천과 이유
      - 반례: 바뀔 글의 낱말이 걸리면 안 되는데 걸리는 경우 하나. 그 레포의 실제 파일이나 지난 PR에서 찾는다. 못 찾으면 지어내지 않고 「반례 못 찾음: <찾아본 곳>」이라고 쓴다
      - 생긴 까닭: 겪은 일이 일어난 원인 한 줄. 「겪은 일」은 무슨 일이 있었는지이고, 여기는 왜 일어났는지다. 회고나 PR에 원인이 없으면 지어내지 않고 「모름」이라고 쓴다
      - 일어난 횟수: 겪은 일이 몇 번 있었는지와 후보가 나온 PR 번호. 셀 수 없으면 「모름」이라고 쓴다. 0으로 쓰지 않는다
      - 규칙을 승인받는 다른 자리(`sdd` 마무리 · 규칙 감사의 결과)도 이 일곱 칸을 보인다. 칸은 이 줄에만 적고, 다른 글은 여기를 가리킨다
   ```

2. 같은 절 「**때.**」 문단 끝에 아래 문장을 더한다.

   ```markdown
   지휘가 없는 프로젝트는 이 절을 돌 때 규칙 감사도 같이 돈다. `rule-auditor`를 한 번 부른다. 값은 `ROOT` · `RULES` · `CHANGED`(「없음」) · `LOG`이고 뜻은 그 에이전트 글 「입력」에 있다. 결과는 후보와 같이 줄마다 묻는다. 「지울 후보」 줄은 마지막으로 쓰인 날을 같이 보인다. 재시도는 0회다. 감사가 표 없이 끝나면 「감사 못 함: <이유>」 한 줄을 내고 후보만 묻는다. 지휘가 있으면 감사는 지휘의 월간 감사가 한다
   ```

3. `plugins/claude-harness/skills/sdd/references/ship.md` 「마무리 멈춤」의 「회고 초안」 줄에서 `규칙 후보 줄(문장 · 이유)과 넣을 파일` 뒤에 `(보이는 칸은 `harness-gaps` 「8. 규칙 후보 모으기」 4번 「묻기」)`를 붙인다. 그 줄의 다른 글자는 바꾸지 않는다.
4. `grep -rn '겪은 일 · 들어갈 파일' plugins/` 로 같은 네 칸을 따로 적은 글이 더 있는지 찾는다. 있으면 그 줄을 「묻기」를 가리키는 말로 바꾸고 끝 메시지에 파일을 적는다. 없으면 「없음」이라고 적는다.

5. 같은 파일 머리의 `allowed-tools`에 `Agent`가 없으면 끝에 더한다. 에이전트를 부르는 다른 스킬(`conductor` 등)의 머리와 같은 꼴로 적는다. 이미 있으면 그대로 둔다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 가 실패 0으로 끝난다(`.claude/harness.json`의 `verify.test`)
- `grep -c '반례 못 찾음' plugins/claude-harness/skills/harness-gaps/SKILL.md` 가 1이다
- `grep -rn '반례:' plugins/claude-harness/skills plugins/claude-harness/docs | wc -l` 이 1이다(칸은 한 곳에만 있다, R-5)
- `grep -c '묻기' plugins/claude-harness/skills/sdd/references/ship.md` 가 1 이상이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. `docs/plans/p6-structure-rules-2026-12-23/ARCHITECTURE.md`의 불변 규칙과 대조한다.
3. 결과는 검증 세션이 `phases/p6-rule-audit/index.json`의 이 step에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 「작업」에 없는 줄을 다듬지 않는다. 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `plugins/claude-harness/templates/` 아래 규칙과 `CLAUDE.md.tmpl`)은 건드리지 않는다.
- 커밋 글과 고치는 글에 사람 이름 · 홈 경로 · 지휘 자리의 글을 쓰지 않는다.
