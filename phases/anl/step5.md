# Step 5: learn-shot-aside

## 읽어야 할 파일

- CLAUDE.md, docs/anl-2026-12-12/{ARCHITECTURE,ADR}.md (ADR-057 결정 5 · 6, D3 A′)
- docs/anl-2026-12-12/DESIGN-DOC.md 「10. 상세 설계」의 learn_shot 줄(step 5에서 바뀐 「Aside 찾기」 · 「Aside 호출 한 번」 · 「출력」 줄)
- plugins/claude-harness/skills/explain/scripts/learn_shot.py (전부)
- plugins/claude-harness/skills/explain/SKILL.md 「저장과 결과 줄」 7 · 기본값 줄
- plugins/claude-harness/skills/explain/assets/learn-template.html 414줄(`.fg-scene`의 `max-height: 60vh`)
- hooks/tests/explain-learn-shot.sh (케이스 다섯)
- Aside REPL 쓰는 법: `aside guide` · `aside guide repl` 출력(읽기만)

## 의도

- 사용자 결정(2026-12-12, 지휘 전달): learn_shot.py는 헤드리스 Chrome 대신 Aside(`aside repl`)로 렌더한다. Aside가 없거나 실패하면 「렌더 점검 못 함」으로 가고 다른 브라우저로 넘어가지 않는다
- 같은 step에서 ③ 리뷰 🟡 두 건을 푼다: 잘린 PNG를 종료 0으로 내지 않는다 · 그림을 펼치지 못한 PNG를 종료 0으로 내지 않는다
- 검증 세션이 Aside로 확인한 것(그대로 따른다): `aside repl --file <js>`는 사람 손 없이 돈다(프로필 connected일 때) · `file://` 주소는 「Cannot navigate to a file URL without local file access」로 거절 · `page.screenshot({path})`는 세션 폴더 밖이면 거절, 경로 없이 부르면 바이트(Buffer)를 준다 · 요소 스크린샷과 기본 스크린샷은 창 높이에서 자른다 · `setViewportSize`로 창을 키운 뒤 찍으면 끝까지 담긴다 · REPL 안 `fs`는 비동기이고 `Buffer`가 있다

## 작업

- `learn_shot.py`
  - Chrome 찾기(`MAC_APPS` · `PATH_NAMES` · `find_browser`)와 그림마다 Chrome을 띄우던 부분 · `step_count`를 지운다
  - Aside 찾기(임시 폴더를 만들기 전에): 환경 변수 `CLAUDE_EXPLAIN_SHOT_ASIDE` 값이 비지 않았으면 그 경로만(실행 파일이 아니면 없음). 없으면 `shutil.which("aside")` → `~/.local/bin/aside`(실행 파일일 때). 못 찾으면 stdout 한 줄 `렌더 점검 못 함: Aside 없음` · 종료 3, 아무 파일도 쓰지 않는다
  - 덧붙인 스타일에 `html.anl-shot .fg-scene { max-height: 540px !important; }`를 더한다(틀의 60vh가 창 높이를 따라가서, 창을 키우면 장면 크기가 바뀐다. 540px는 화면 높이 900px의 60%)
  - 덧붙인 스크립트: 복제마다 `LRN.setStep`을 부른 뒤 `document.documentElement`에 `data-anl-shot-bottom`(`.anl-shot-box`의 문서 기준 아래 끝, `Math.ceil(getBoundingClientRect().bottom + window.scrollY)`) · `data-anl-shot-clones`(넣은 복제 수) · `data-anl-shot-steps`(`n`)를 적는다. 그림을 못 찾아 일찍 끝나면 아무 속성도 적지 않는다
  - 임시 폴더(`sheet.html`이 든 곳)를 `http.server.ThreadingHTTPServer(("127.0.0.1", 0), SimpleHTTPRequestHandler(directory=<임시 폴더>))`로 데몬 스레드에 띄운다. 요청 기록은 찍지 않는다(`log_message`를 덮어 빈 함수로). 끝나면 어느 경로로 나가든 `shutdown()` · `server_close()`
  - REPL 스크립트 `<임시 폴더>/shot.js`를 쓴다. 비유 그림 i마다(0부터) 차례로, 한 그림의 실패가 다음 그림을 막지 않게 `try`로 감싼다:
    1. `openTab('http://127.0.0.1:<포트>/sheet.html#anl-shot=' + i)` → `setViewportSize({ width: 800, height: 1000 })` → `sleep(800)`
    2. `evaluate`로 세 속성을 읽는다. 속성이 없거나 복제 수가 1보다 작거나 단계 수와 다르면 `console.log('ANLFAIL ' + i + ' unfold')`
    3. 아니면 높이 = 아래 끝 + 40. 16000을 넘으면 `console.log('ANLFAIL ' + i + ' height ' + 높이)`
    4. 아니면 `setViewportSize({ width: 800, height: 높이 })` → `sleep(500)` → `const b = await page.screenshot({ type: 'png' })` → `console.log('ANLPNG ' + i + ' ' + b.toString('base64'))`
    5. `closeTab`. 예외가 나면 `console.log('ANLERR ' + i + ' ' + 한 줄 메시지)`
    - REPL은 `const`/`let`이 호출 사이에 남으니 그림마다 블록 안에 이름을 둔다
  - `subprocess.run([aside, "repl", "--agent", "claude-code", "--title", "explain 렌더 점검", "--file", <shot.js>], capture_output=True, text=True, timeout=180)`
  - 결과 판정(이 차례로):
    - `OSError` · 시간 초과 · 종료 코드 0 아님 → stdout `렌더 점검 못 함: Aside 실패 · <stderr 또는 stdout 첫 줄, 120자까지 | 180초 넘김>` · 종료 3
    - `ANLERR` 줄이 있거나, 어떤 그림 i에 `ANLPNG` · `ANLFAIL` 줄이 하나도 없으면 → stdout `렌더 점검 못 함: Aside 실패 · <ANLERR 메시지 또는 「그림 <id> 결과 없음」>` · 종료 3
    - 그림 차례로 첫 `ANLFAIL`이 있으면 → stderr `learn_shot: <파일 이름>: 렌더 실패 <그림 id> · 그림을 단계마다 펼치지 못함` 또는 `… · 높이 <높이>px가 상한 16000px를 넘음` · 종료 2. stdout에는 아무것도 내지 않는다
    - 모두 `ANLPNG`면 base64를 풀어 `<임시 폴더>/<NN>-<그림 id 또는 analogy>.png`로 쓰고 절대 경로를 한 줄씩 stdout · 종료 0
  - 독스트링: Aside로 렌더한다 · Aside 찾는 차례 · 임시 폴더를 렌더하는 동안만 127.0.0.1에 띄운다 · 종료 코드(0 PNG 경로 / 2 인자 · 파일 오류 · 렌더 실패(펼치지 못함 · 높이 상한) / 3 렌더 점검 못 함(Aside 없음 · 실패)) · 「Aside가 안 되면 다른 브라우저로 넘어가지 않는다」 · 정본은 하네스 레포 ADR-057
- `SKILL.md` 「저장과 결과 줄」
  - 7 첫 문장 뒤에 「렌더는 Aside(`aside` CLI)로 한다. Aside 앱이 켜져 있고 프로필이 연결돼 있어야 한다」를 더한다
  - 종료 3 갈래의 「(「렌더 점검 못 함: 브라우저 없음」)」을 「(「렌더 점검 못 함: …」, Aside 없음 · 실패)」로 바꾼다
  - 종료 2 갈래의 「(파일 오류 · 렌더 실패)」를 「(파일 오류 · 렌더 실패: 그림을 펼치지 못함 · 높이 상한)」로 바꾼다
  - 기본값 줄의 「브라우저가 없으면 렌더 점검 없이 끝내고 결과 첫 줄에 적는다」를 「Aside가 없거나 실패하면 렌더 점검 없이 끝내고 결과 첫 줄에 적는다. 다른 브라우저로 넘어가지 않는다」로 바꾼다
- 틀 · learn_check.py · references는 바꾸지 않는다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.typecheck` · `verify.build`: 비어 있다. `python3 -m py_compile plugins/claude-harness/skills/explain/scripts/learn_shot.py`는 구현 세션도 돌려도 된다
- `verify.$step.test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다. 이 컴퓨터는 Aside가 연결돼 있어 실제 렌더 케이스가 돈다(건너뜀이면 판정 재료로 쓰지 않는다)
- 엣지 5축:
  - 빈 값·경계: `learn_shot_long_figure_not_cut`(깨지는 곳 줄을 길게 채운 큰 그림 → 종료 0 · 첫 PNG 높이 3000px 이상)
  - 비정상 입력: 해당 없음: 인자 · 파일 오류 경로는 바뀌지 않는다
  - 실패 경로: `learn_shot_no_aside_exit3` · `learn_shot_aside_fails_exit3`(프로필 연결 안 됨을 흉내 낸 가짜 실행 파일) · `learn_shot_over_height_cap_exit2`
  - 상태 전이: `learn_shot_renders_png_per_analogy`(정상 흐름). 그림을 못 찾게 한 변이(덧붙인 스크립트의 그림 번호를 어긋나게)를 이 테스트가 잡는지는 검증 세션이 판정 때 한 번 돌려 본다
  - 동시성: 해당 없음: Aside 호출 한 번 안에서 그림을 차례로 찍는다
- 검증 세션이 테스트 커밋에서 고친 것: `hooks/tests/explain-learn-shot.sh`(케이스 다섯) · `hooks/test-map.tsv`(틀 줄에 렌더 테스트)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 빌드는 돌려도 된다. 스크립트를 손으로 한 번 돌려 보는 것도 된다(사용자 Aside에 시크릿 창이 잠깐 열린다).
2. 아키텍처 체크리스트 대조 — `docs/anl-2026-12-12/ARCHITECTURE.md` 「경계 · 의존 방향」(표준 파이썬 + `learn_check.py`만 · 임시 폴더 하나에만 쓰기 · 127.0.0.1에만 띄우기 · 다른 브라우저로 넘어가지 않기).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/anl/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 플러그인 글에 하네스 ADR 번호를 쓰면 앞에 「하네스 레포」를 붙인다(`hooks/tests/adr-prefix.sh`가 본다).
- Aside 설정(`aside settings` · 로컬 파일 접근 · 계정)을 바꾸지 않는다. 임시 서버는 127.0.0.1에만 띄운다. 다른 프로세스를 이름으로 죽이지 않는다(`pkill -f` 금지).
- 커밋은 `learn_shot.py` · `SKILL.md` 두 파일만 경로를 지정해 올린다(`git commit -am` 금지). 작업 폴더의 `phases/` · `docs/` 변경은 검증 세션 몫이다.
