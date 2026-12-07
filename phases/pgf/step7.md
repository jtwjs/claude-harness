# Step 7: rqm-pointer

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/request-map/SKILL.md 「틀과 저장」 1 · 2번(고칠 파일)
- plugins/claude-harness/skills/tutorial/assets/tutorial-template.html 의 `<section id="ch-3">` · 「페이지 지도 칸:」 주석 · 페이지 지도 지도 항목(고칠 파일, 속성 더하기만)
- 이 동작을 단언하는 기존 자동 테스트: 없음

## 의도

- 채우는 수용 조건: 틀을 나눠 쓰는 request-map이 페이지 지도 장을 빠짐없이 지운다(ADR-050 결과 「틀 나눠 쓰기」). 지휘 승인: request-map 글 한 줄은 이 트랙 PR에서 고친다
- 왜: request-map 「틀과 저장」 2번은 지울 칸을 「틀의 페이지 지도 칸(`pages`)」으로 가리킨다. 틀에서 `pages`는 페이지 흐름 그림 안의 부품 하나다. 페이지 지도 장은 `<section id="ch-3">` 통째(들어가기 · 흐름 그림 · 묶음 화면 · 결정 카드)와, 「페이지 지도 칸:」 주석이 달린 지도 항목이다. `pages`만 지우면 남은 ch-3 섹션을 1번 「틀의 장 칸을 앞에서부터 1~4장으로 쓴다」가 request-map의 3장으로 쓴다(추정, 실제 실행은 안 함)

## 작업

지휘 고침(2026-12-07): 지울 대상을 장 칸 id(`ch-3`)로 가리키지 않는다. 장 칸 id는 장 수에 따라 밀리는 자리라, tutorial 장이 바뀌면 request-map이 엉뚱한 장을 지울 수 있다. 틀에 고정 표시를 더하고 그것으로 가리킨다.

1. 틀 `tutorial-template.html`: 페이지 지도 몫 요소 7개에 속성 `data-part="page-map"`을 더한다. 더하기만 하고 class · id · 주석 · 다른 속성은 그대로 둔다
   - 페이지 지도 장 `<section id="ch-3" class="layer">`
   - 장 흐름 그림의 페이지 지도 `.mnode`와 그 바로 앞 `.mlink`
   - 영역 행의 페이지 지도 `li`
   - 한 줄 이야기의 페이지 지도 `.node`와 그 바로 앞 `svg.arr`
   - 장 카드의 페이지 지도 `a.chap`
2. `plugins/claude-harness/skills/request-map/SKILL.md` 「틀과 저장」 2번 한 줄만 고친다.

- 지금 글: 「틀의 페이지 지도 칸(`pages`). 페이지 지도 칸은 같이 도는 다른 트랙이 틀에 더할 칸이다. 지금 틀에 없으면 할 일이 없다.」
- 바꿀 뜻(평이한 문장, 한 문장에 사실 하나):
  - 틀에서 `data-part="page-map"`이 붙은 요소를 모두 지운다. 페이지 지도 장 칸과, 장 흐름 그림 · 영역 행 · 한 줄 이야기 · 장 카드의 페이지 지도 항목이다
  - 이 장은 1번에서 장 칸을 세기 전에 지운다. 남은 장 칸 넷을 앞에서부터 1~4장으로 쓰고 id를 `ch-1`~`ch-4`로 다시 붙인다
- 같은 줄의 다른 지울 칸(1장 화면들 · 결정 카드 · `.chap-d` 등)과 「What 장은 없다.」는 그대로 둔다

3. 사용자 결정(2026-12-07, 지휘 승인 — 같은 파일 · 한 줄): request-map SKILL.md 「지키는 것」의 `.env` 줄(지금 103행 「`.env`로 시작하는 파일은 열지 않는다. 이름과 위치만 쓴다. …」) 한 줄을 바꾼다
   - 바꿀 뜻: `.env.example`만 열 수 있다. 결과에는 키 이름만 쓰고 값은 쓰지 않는다. 그 밖의 `.env*`는 열지 않는다. 이름과 위치만 쓴다. 「안 읽은 곳」 글(「범위 밖(비밀값 파일이라 열지 않음)」)은 그 밖의 `.env*`에 그대로 둔다
   - 「값은 쓰지 않는다」는 지휘가 붙인 안전 줄이다(견본 파일에 실제 값이 든 레포가 있을 수 있음)
   - 35행(「`.env`로 시작하는 파일은 이름과 위치만 적고 연결 증거로 쓰지 않는다」)도 같은 결정으로 맞춘다(지휘 승인): `.env.example`의 키 이름은 연결 「주장」의 증거로 쓸 수 있다. 값은 쓰지 않는다. 그 밖의 `.env*`는 이름과 위치만 적고 증거로 쓰지 않는다. 「이 줄은 아키텍처 지도 규칙보다 앞선다」는 그대로 둔다

## Acceptance Criteria

- 타입 검사 · 빌드: 이 레포 `verify`에 없음
- `verify.$step.test` 통과(`bash hooks/test.sh --since {since}`) — 검증 세션이 판정한다
- request-map SKILL.md에서 `grep -c '(\`pages\`)'` 가 0 · `grep -c 'data-part="page-map"'` 가 1 · `grep -c 'ch-3'` 가 0 · `grep -c '같이 도는 다른 트랙'` 가 0
- 틀에서 `grep -c 'data-part="page-map"'` 가 7 · 그 7개가 위 목록 요소에 붙음(검증 세션이 DOM으로 대조) · `git diff <시작 sha> -- 틀 | grep -c '^-[^-]'` 가 7(속성 더한 줄만 바뀜) · class 이름 집합이 시작 sha와 같음
- 범위: `git diff --name-only <step 7 시작 sha>` 가 틀과 request-map/SKILL.md 둘뿐이고, request-map 쪽 지운 줄이 3(지울 칸 줄 · `.env` 두 줄)
- `.env` 줄: request-map SKILL.md에서 `grep -c '.env.example'` ≥ 1 · `grep -c '값은 쓰지 않는다'` ≥ 2(두 줄 모두) · `grep -c '열지 않는다'` ≥ 1
- tdd: false 이유: 스킬 글 한 줄이고 「필요한 테스트」에 드는 동작이 없다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 틀의 ch-3 섹션 · 「페이지 지도 칸:」 주석 개수와 글이 맞는지 대조한다.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/pgf/index.json`의 step 7에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. `docs/rqm-2026-12-07/` 는 건드리지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: 틀에 속성 더하기 말고 다른 수정이 필요하거나, request-map 글의 다른 줄을 고쳐야 하면 멈춘다.
