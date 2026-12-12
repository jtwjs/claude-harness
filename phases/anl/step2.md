# Step 2: learn-shot-script

## 읽어야 할 파일

- CLAUDE.md, docs/anl-2026-12-12/{PRD,ARCHITECTURE,ADR}.md (ADR-057 결정 5 · 6)
- docs/anl-2026-12-12/DESIGN-DOC.md 「10. 상세 설계」의 `learn_shot.py` 줄 전부 · 「11. 공통 관심사」
- plugins/claude-harness/skills/explain/scripts/learn_check.py (`TreeBuilder` · `Node` · `is_fig` · `main`의 종료 코드 · stderr 한 줄 꼴)
- plugins/claude-harness/skills/explain/scripts/learn_path.py 71줄 근처 (`CLAUDE_EXPLAIN_LEARN_CONFIG` 환경 변수 꼴)
- plugins/claude-harness/skills/explain/assets/learn-template.html 1338-1400줄 (`root.classList.add('lrn-js')` · `window.LRN` · `LRN.setStep` · `LRN.steps`), 225-236줄(`html.deck-on` · `.deck`), 135-142줄(단계 숨김 · `.is-new` 애니메이션)

## 의도

- 채우는 수용 조건: AC-5 · AC-6 — 저장 뒤 비유 그림을 단계마다 찍는 렌더 스크립트. 브라우저가 없으면 통과로 보이지 않게 종료 3

## 작업

- 새 파일 `plugins/claude-harness/skills/explain/scripts/learn_shot.py`(실행 비트 · `#!/usr/bin/env python3` · 독스트링에 Usage · 종료 코드 · 「입력 파일은 읽기만 하고, 쓰는 곳은 임시 폴더 하나」)
  - `python3 learn_shot.py <결과 HTML>`. 인자가 하나가 아니면 stderr `learn_shot: 사용법: learn_shot.py <결과 HTML>` · 종료 2
  - 표준 파이썬만 쓴다. 같은 폴더 `learn_check.py`의 `TreeBuilder`로 비유 그림을 고른다(`sys.path`에 스크립트 폴더를 넣고 가져온다, 이 레포 다른 스크립트의 `# noqa: E402` 꼴)
  - 순서: ① 인자 · 파일 읽기(못 읽으면 stderr `learn_shot: <파일 이름>: 파일 없음` 또는 `읽을 수 없음` · 종료 2) ② 브라우저 찾기 ③ 비유 그림 고르기 ④ 임시 폴더 · `sheet.html` ⑤ 그림마다 브라우저 한 번 ⑥ 경로 출력
  - ② 브라우저 찾기(임시 폴더를 만들기 전에): 환경 변수 `CLAUDE_EXPLAIN_SHOT_BROWSER` 값이 비지 않았으면 그 경로만 본다(실행 파일이 아니면 없음). 없으면 차례로 `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome` · `/Applications/Chromium.app/Contents/MacOS/Chromium` · `/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge` → `shutil.which`로 `google-chrome` · `google-chrome-stable` · `chromium` · `chromium-browser` · `microsoft-edge`. 못 찾으면 stdout 한 줄 `렌더 점검 못 함: 브라우저 없음` · 종료 3. 이때 아무 파일도 쓰지 않는다
  - ③ `figure` 중 클래스 `fig` · `data-kind="analogy"` · `data-callback` 없음을 문서 차례로. 0개면 stdout `찍을 비유 그림 없음` · 종료 0
  - ④ `tempfile.mkdtemp(prefix="explain-shot-")`. `sheet.html` = 입력 글에서 마지막 `</body>` 바로 앞에 덧붙인 `<style>` · `<script>`(없으면 글 끝에 붙인다). 입력 파일은 고치지 않는다
  - 덧붙인 스크립트(틀 스크립트 뒤에 돈다): `location.hash`에서 `anl-shot=<i>`를 읽어 i번째(0부터) 비유 그림(③과 같은 고르기, `document.querySelectorAll('figure.fig[data-kind="analogy"]:not([data-callback])')`)을 찾는다. `document.documentElement`에서 `deck-on`을 떼고 `anl-shot`을 붙인다. 덧붙인 스타일: `html.anl-shot .deck { display: none !important; }` · `html.anl-shot .is-new { animation: none !important; }` · 새 상자 폭 760px 가운데. 새 상자(`body` 맨 앞)에 같은 칸(그림이 `#big` 안이면 `#big`, 아니면 `closest('section.layer')`) 첫 `p.kid`(그림 밖) 복사본 → 단계 k마다 작은 머리 글 `<id> · k / n단계`와 그림 복제(id `<id>-shot-<k>`, 안의 `.fig-ctrl` 뗌)를 넣고 `LRN.setStep(복제, k)`. `n`은 `LRN.steps(그림)`. `window.LRN`이 없으면 복제 하나를 그대로 둔다
  - ⑤ 그림 i마다 `subprocess.run([브라우저, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--no-default-browser-check", f"--user-data-dir={임시}/profile", f"--window-size=800,{min(16000, 260 + 720 * 단계 수)}", "--virtual-time-budget=3000", f"--screenshot={png}", sheet_uri + f"#anl-shot={i}"], timeout=60, capture_output=True)`. 단계 수는 그림의 `data-steps`(없거나 숫자가 아니면 1, 1보다 작으면 1). PNG 이름은 `{i+1:02d}-{그림 id 또는 'analogy'}.png`. `sheet_uri`는 `Path(...).resolve().as_uri()`
  - 브라우저가 0이 아닌 코드로 끝나거나 60초를 넘기거나 PNG가 없으면 stderr `learn_shot: <파일 이름>: 렌더 실패 <그림 id> · <이유 한 마디>` · 종료 2(남은 그림은 찍지 않는다). traceback을 내지 않는다
  - ⑥ PNG 절대 경로를 stdout에 한 줄씩 · 종료 0
- 이 step에서 SKILL.md · references · 틀은 바꾸지 않는다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.typecheck` · `verify.build`: 비어 있다. `python3 -m py_compile plugins/claude-harness/skills/explain/scripts/learn_shot.py`는 구현 세션도 돌려도 된다
- `verify.$step.test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 비유 그림 0개는 「찍을 비유 그림 없음」 한 줄이고, 「필요한 테스트」 3(나머지 기능은 정상 하나)에 따라 테스트하지 않는다
  - 비정상 입력: 해당 없음: 인자 · 파일 오류는 `learn_check.py`와 같은 꼴이고 따로 테스트하지 않는다
  - 실패 경로: `learn_shot_no_browser_exit3`(`CLAUDE_EXPLAIN_SHOT_BROWSER`를 없는 경로로 · `TMPDIR`을 테스트 폴더로 → 종료 3 · stdout 「렌더 점검 못 함」 · 그 폴더 아래 PNG 0개)
  - 상태 전이: `learn_shot_renders_png_per_analogy`(학습용 틀 복사본 입력 → 종료 0 · 출력 경로 3줄이 모두 있는 PNG · 입력 파일 해시 그대로. 브라우저가 없는 컴퓨터면 통과로 세지 않고 「건너뜀」 한 줄)
  - 동시성: 해당 없음: 그림마다 브라우저를 차례로 한 번씩 띄운다
- 새 테스트 파일 `hooks/tests/explain-learn-shot.sh`(검증 세션이 쓴다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 빌드는 돌려도 된다. 스크립트를 손으로 한 번 돌려 보는 것도 테스트 실행이라 하지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/anl-2026-12-12/ARCHITECTURE.md` 「경계 · 의존 방향」(표준 파이썬 + `learn_check.py`만 · 임시 폴더 하나에만 쓰기 · 임시 프로필) · 불변 규칙(입력 HTML 무변경).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/anl/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 플러그인 스크립트에서 개발 쪽 파일(`hooks/` · `scripts/` · `docs/`)을 불러오지 않는다(루트 CLAUDE.md 「구조」).
- 사용자 브라우저 프로필로 띄우지 않는다(`--user-data-dir` 늘 임시). 다른 브라우저 프로세스를 이름으로 죽이지 않는다(`pkill -f` 금지).
