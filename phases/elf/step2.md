# Step 2: skill-text

## 읽어야 할 파일

- CLAUDE.md, docs/elf-2026-12-12/{PRD,ARCHITECTURE}.md
- docs/elf-2026-12-12/DESIGN-DOC.md 「맥락」의 헷갈림 넷 · 장면 구도 · 「4. 고른 안과 버린 안」
- plugins/claude-harness/skills/explain/SKILL.md 73-75 · 85-86 · 97 · 122 · 127줄
- plugins/claude-harness/skills/explain/references/learn-look.md 245줄
- plugins/claude-harness/skills/explain/references/figure-kinds.md 344-358줄(「6. 다 그린 뒤 점검」)
- step 1에서 바뀐 `learn_shot.py` 독스트링(렌더 결과를 「그림」으로 부른다)

## 의도

- 채우는 수용 조건: AC-4(스킬 글 다섯 줄 · 「PNG」 → 「그림」). AC-5(새 판)의 바탕
- tdd: false — 글만 바뀐다. 맞는지는 grep 대조(검증 세션)와 step 3 새 판이 받친다

## 작업

아래 글을 그대로 쓴다. 「→」 왼쪽은 지금 글, 오른쪽은 바꾼 글이다. 줄 번호는 9ebf667 기준이다.

- `SKILL.md`
  1. 75줄(「깊이는 면접에서 …」 단락) 바로 뒤에 빈 줄 하나와 새 단락 하나를 더한다:
     「개념 대상 원리 층의 「이 레포의 실제 코드 한 곳」은 이 레포에서 그 개념이 쓰인 곳이다. 쓰인 곳이 없으면 코드를 지어내지 않는다. 원리 층 설명 칸에 「이 레포에 쓰인 곳 없음」 한 줄을 두고, 아래 「대상에 코드가 없으면」 줄대로 표 줄 · 흐름 상자로 그린다.」
  2. 85줄: 「장마다 그림 카드 밖 설명 글은 400자 이하다. 세는 법은 하네스 레포 ADR-054 결정 2다(그림 카드 안 글 · 문항 장 · 출처 · 결과 줄 장은 세지 않는다).」 → 「장마다 그림 카드 밖 글은 400자 이하다. 제목 · 머리표(`p.layer-no` · `p.slide-k`) · 안내(`p.hint`) · 링크 글 · 12살 단락도 센다. 글 덩어리마다 앞뒤 공백을 뗀 글자 수를 더한다. 그림 카드 안 글 · 문항 장 · 출처 · 결과 줄 장은 세지 않는다(하네스 레포 ADR-054 결정 2).」
  3. 86줄: 「칸에는 그 층 비유 한 구절만 둔다. 쓸 비유가 없으면 「비유 없음」을 쓴다.」 → 「칸에는 그 층 비유 한 구절만 둔다. 구절은 그 층 비유 그림 장면에서 따온다. 지도 행은 그 행이 가리키는 층을 따른다. 그 층에 비유 그림이 없으면(응용 층 0개일 때) 「비유 없음」을 쓴다.」
  4. 97줄: 「복습 2문항을 더해 결과 줄 분모는 11이다.」 뒤에 이어 쓴다: 「복습 문항을 지우고 `p.none` 줄을 두면 분모는 남은 문항 수다(틀 JS가 남은 `.q[data-n]`을 센다). 남은 문항의 `data-n`은 다시 매기지 않는다. 사전 시험 정답 자리(`.pre-reveal[data-q]`)가 그 번호를 가리킨다.」
  5. 122줄: 「출력 PNG를 하나씩 읽고」 → 「출력 그림을 하나씩 읽고」
  6. 127줄: 「렌더 점검 PNG와 그 복사본 HTML은」 → 「렌더 점검 그림과 그 복사본 HTML은」
- `references/learn-look.md` 245줄: 「`data-n`은 문서 순서대로 1부터 매긴다.」 → 「`data-n`은 문서 순서대로 1부터 매긴다. 복습 문항을 지워 빈 번호는 그대로 두고 뒤 번호를 다시 매기지 않는다(사전 시험 정답 자리 `data-q`가 번호를 가리킨다).」
- `references/figure-kinds.md`
  1. 350줄: 「3. 같은 HTML의 다른 비유 장면과 장소 · 배치가 다른가?」 → 「3. 같은 HTML의 다른 비유 장면과 장소 · 배치가 다른가? 배치는 큰 사물 둘의 자리를 한 줄로 적어 견준다(예: 「왼쪽 건물 · 오른쪽 바깥 집」). 장소가 달라도 이 줄이 같으면 배치가 같은 것이다. 다시 그린다.」
  2. 352줄: 「렌더 뒤 점검(`learn_shot.py`가 낸 PNG를 보고):」 → 「렌더 뒤 점검(`learn_shot.py`가 낸 그림을 보고):」
  3. 357줄: 「4. 같은 HTML의 다른 비유 장면과 비슷해 보이나?」 → 「4. 같은 HTML의 다른 비유 장면과 비슷해 보이나? 큰 사물의 자리(왼쪽 · 오른쪽 · 위 · 아래 · 안 · 밖)가 같으면 비슷한 것이다.」
- 그 밖의 줄 · 파일은 바꾸지 않는다(틀 HTML · `learn_check.py` · `area-map.md` 포함)

## Acceptance Criteria

- `.claude/harness.json`의 `verify.typecheck` · `verify.build`: 비어 있다
- `verify.$step.test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다
- 검증 세션 grep 대조: 위 아홉 자리마다 바꾼 글이 있고, `grep -n 'PNG' plugins/claude-harness/skills/explain/SKILL.md plugins/claude-harness/skills/explain/references/figure-kinds.md`가 렌더 결과를 가리키는 줄을 내지 않는다
- 엣지 5축: 해당 없음: 글만 바뀌고 동작은 step 3 새 판이 본다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/elf-2026-12-12/ARCHITECTURE.md` 「코드 지도」의 글 세 파일 줄.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/elf/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 플러그인 글에 하네스 ADR 번호를 쓰면 앞에 「하네스 레포」를 붙인다(`hooks/tests/adr-prefix.sh`가 본다).
- 커밋은 위 세 파일만 경로를 지정해 올린다(`git commit -am` 금지). 작업 폴더의 `phases/` · `docs/` 변경은 검증 세션 몫이다.
