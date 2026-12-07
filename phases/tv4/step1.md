# Step 1: no-check

## 읽어야 할 파일

- CLAUDE.md, docs/tv4-2026-12-07/PRD.md · ARCHITECTURE.md(「코드 지도」 explain 네 줄) · ADR.md(ADR-048)
- plugins/claude-harness/skills/explain/references/area-map.md (전체)
- plugins/claude-harness/skills/explain/references/learn-look.md 「지도 칸과 체크포인트」 절(185줄부터 끝까지)
- plugins/claude-harness/skills/explain/assets/learn-template.html — 체크가 걸린 자리: CSS 151 · 232 · 239-240 · 262줄, 지도 화면 347-352줄, 층 끝 화면 세 곳(444-451 · 535-542 · 635-642줄 부근), JS `run('rail', …)`(767-825줄 부근) · `run('checkpoint', …)`(827-865줄 부근)
- plugins/claude-harness/skills/explain/SKILL.md 90줄(면접용 설명 칸 줄 끝의 체크포인트 문장)
- 이 동작을 단언하는 기존 자동 테스트: 없음(`grep -rln 'checkbox\|cp-btn\|area-map' hooks/` 0건, 검증 세션 확인)

## 의도

- 채우는 수용 조건: AC-8 — 영역 지도를 쓰는 곳 전부에서 체크 칸 · 체크 동기화를 빼고, explain 학습용 층 끝 단추는 도착 표 한 줄 채우기만 한다(ADR-048 D1 · D3). 브라우저 확인은 step 4에서 한다
- AC-4의 「왼쪽 지도 칸 체크 칸 0개」는 이 step의 틀 JS 변경으로 튜토리얼에도 간다(튜토리얼은 이 틀의 `<script>`를 넣어 쓴다)

## 작업

explain 쪽 네 파일만 고친다. 튜토리얼 파일(`skills/tutorial/**`)은 이 step에서 고치지 않는다.

1. `plugins/claude-harness/skills/explain/references/area-map.md`
   - 첫 단락의 「읽는 동안 지도로 돌아와 답한 영역에 체크한다」를 빼고 「읽는 동안 왼쪽 지도 칸에서 지금 어느 자리인지 본다」로 바꾼다
   - 규칙 1에 한 문장을 더한다: 답하는 자리가 장인 스킬(튜토리얼)은 장 하나가 영역 하나라 장 수만큼 둔다. 상한이 없다(하네스 레포 ADR-047). explain 학습용은 3~5 그대로다
   - 규칙 6(체크 칸)을 지운다. 규칙 7을 6으로 올리고 「답하는 자리마다 끝에 지도로 가는 링크(`href="#map"`)를 둔다. 링크 글과 놓는 자리는 이 파일을 가리킨 스킬이 정한다」로 쓴다
   - 「HTML 꼴」: `<p class="hint">…체크하세요</p>` 줄을 지운다. 행 꼴은 `<li><span class="map-q">질문</span> <a href="#자리-id">자리 이름</a></li>`다(`label` · `input` 없음). 답하는 자리 끝 예시는 `<p class="back"><a href="#map">지도로 돌아가기</a></p>`다
2. `plugins/claude-harness/skills/explain/references/learn-look.md` 「지도 칸과 체크포인트」
   - 틀 JS가 행마다 읽는 것: `.map-q` 글 · `a[href]`(체크 칸 없음)
   - 「행의 체크와 `#map`의 체크 칸은 서로 맞춘다」 · 「체크는 저장하지 않는다」 줄을 지운다
   - 「지금」 표시 · 행을 누르면 그 자리 첫 장으로 감은 그대로 둔다
   - 체크포인트: 답하는 자리 끝 장에 `button.cp-btn`을 둔다. 누르면 그 단추가 든 자리 id의 도착 표 줄(`tr[data-row=<자리 id>]`)을 채운다(`filled`). 방금 채운 줄 하나만 강조한다(`just`). 단추는 꺼지고 글이 「✓ 채웠다」로 바뀐다. 지도 행은 건드리지 않는다
   - 「없으면 건너뛴다」 표는 그대로 둔다
3. `plugins/claude-harness/skills/explain/assets/learn-template.html`
   - CSS: `.map li:has(input:checked)` 줄 · `.rail-map input` 줄 · `.rail-map li.done` 두 줄 · 폰 폭 안의 `html.deck-on .rail-map input` 줄을 지운다. 다른 CSS는 그대로다
   - 지도 화면: 행 셋에서 `<label><input type="checkbox"> ` 와 `</label>`를 지운다(`<li><span class="map-q">…</span> <a href="#concept">개념</a></li>` 꼴). 347줄 안내 글을 「층마다 답할 질문이에요. 왼쪽 지도 칸에서 지금 어느 층인지 보여요.」로 바꾼다
   - 층 끝 화면 세 곳: `cp-k`를 「<층> 층 끝 · 도착 표」로, `cp-t`를 「누르면 도착 표의 <층> 줄이 채워져요.」로, 단추 글을 「도착 표 채우기」로, `back` 줄을 `<p class="back"><a href="#map">지도로 돌아가기</a></p>`로 바꾼다
   - JS `run('rail', …)`: 지도 행마다 번호 · 질문 · 「지금」 · 누르면 이동만 만든다. 체크 칸 생성 · `src` 체크 칸 읽기 · `sync` · `count` · 「지도 n / N 칸 체크」 줄을 지운다. `lrn:slide` 때 「지금」 · 장 위치를 바꾸는 동작은 그대로다
   - JS `run('checkpoint', …)`: 지도 행 찾기 · 체크(`items` · `lis`)를 지운다. 도착 표 줄 채우기 · 복사본 붙이기는 그대로다. 단추 글은 「✓ 채웠다」
   - 다른 JS(`run` 감싸기 · 넘기기 · 그림 단계 · 퀴즈 · 결과 줄)는 바꾸지 않는다
4. `plugins/claude-harness/skills/explain/SKILL.md` 90줄의 「누르면 그 층의 지도 칸이 체크되고, 도착 표의 그 층 한 줄(증상 → 더하는 것 → 새 대가)이 채워진다」를 「누르면 도착 표의 그 층 한 줄(증상 → 더하는 것 → 새 대가)이 채워진다」로 바꾼다. 그 줄의 다른 문장은 그대로다

지킬 것(ARCHITECTURE 「불변 규칙」): 외부 요청 0개 · 색 값은 `learn-look.md` 변수 표 밖에서 쓰지 않는다 · 학습용 틀 JS는 없는 기능을 건너뛰고 오류를 내지 않는다(하네스 레포 ADR-041 D4) · 층 · 칸 순서와 id · 퀴즈 · 결과 줄 꼴 · 저장 스크립트 경로는 그대로다.

## Acceptance Criteria

- 타입 검사 · 빌드: 이 레포 `verify`에 없음
- `verify.$step.test` 통과(`bash hooks/test.sh --since {since}`) — 검증 세션이 판정한다
- 체크 칸 없음: `grep -c 'checkbox' plugins/claude-harness/skills/explain/assets/learn-template.html` 가 0 · `grep -c '체크' plugins/claude-harness/skills/explain/references/area-map.md` 가 0 · `grep -cE 'checkbox|체크 칸|체크는 저장' plugins/claude-harness/skills/explain/references/learn-look.md` 가 0
- 단추 글: `grep -c '>도착 표 채우기<' plugins/claude-harness/skills/explain/assets/learn-template.html` 가 3
- explain 글: `grep -c '지도 칸이 체크' plugins/claude-harness/skills/explain/SKILL.md` 가 0
- 장 수만큼: `grep -c 'ADR-047' plugins/claude-harness/skills/explain/references/area-map.md` 가 1 이상
- JS 문법: 틀의 `<script>` 본문을 뽑아 `node --check` 종료 0(`awk '/<script>/{f=1;next}/<\/script>/{f=0}f' plugins/claude-harness/skills/explain/assets/learn-template.html > "$TMPDIR/lt.js" && node --check "$TMPDIR/lt.js"`)
- 튜토리얼 그대로: `git diff --quiet <step 1 시작 sha> -- plugins/claude-harness/skills/tutorial` 종료 0
- tdd: false 이유: 틀 · 규칙 글이고 「필요한 테스트」 (가)~(바)에 드는 동작이 없다. 브라우저 동작(콘솔 오류 0 · 도착 표 채움)은 step 4 실제 환경에서 본다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. `node --check`는 문법 검사라 구현 세션도 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/tv4-2026-12-07/ARCHITECTURE.md` 「불변 규칙」 · 「경계 · 의존 방향」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/tv4/index.json`의 step 1에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: 위 네 파일 밖(튜토리얼 틀 · 튜토리얼 SKILL.md 포함)을 고쳐야 하면 고치지 않고 검증 세션에 이유를 보내고 멈춘다.
