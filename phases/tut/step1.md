# Step 1: skill-text

## 읽어야 할 파일

- CLAUDE.md, docs/tut-2026-12-06/PRD.md, docs/tut-2026-12-06/ARCHITECTURE.md, docs/tut-2026-12-06/ADR.md, docs/tut-2026-12-06/DESIGN-DOC.md 「10. 상세 설계」 · 「8. 상황별 동작」
- 스킬 글 규칙: plugins/claude-harness/docs/principles/write-for-agents.md
- 따를 꼴(읽기만, 고치지 않는다): plugins/claude-harness/skills/explain/SKILL.md (frontmatter · 「저장과 결과 줄」 · 범위 · 보고 형식 · 재시도 상한 · 기본값 줄의 꼴), plugins/claude-harness/skills/how/SKILL.md (「어떻게 도나」 · 「안 읽은 곳」)
- plugins/claude-harness/skills/explain/references/area-map.md (가리킬 규칙. 「쓰는 곳」 줄만 고친다)
- README.md 스킬 표(`| 슬래시 입구 |` 줄들)

## 의도

- 채우는 수용 조건: AC-7 · AC-8 — 새 스킬 `tutorial`의 글(읽기 순서 · 장 · 렌즈 · 저장)과 아키텍처 지도 규칙 한 곳, 영역 지도 규칙을 가리키기, README 한 줄. AC-1~AC-6의 동작은 이 글이 정하고, step 2 틀과 step 3 실제 환경에서 본다

## 작업

1. 새 파일 `plugins/claude-harness/skills/tutorial/SKILL.md`
   - frontmatter: `name: tutorial` · `description` · `argument-hint: [레포 경로] [학습용 | 포트폴리오용] [폴더 · 기능]` · `disable-model-invocation: true`
   - description 첫 문장은 「레포 하나 전체를 Why → What → How 순서의 장 3~5개로 읽게 하는 HTML 한 장을 로컬 폴더에 쓴다」 꼴로 시작한다. 같은 description 안에 렌즈 둘(학습용 기본 · 포트폴리오용) · 「변경 · 기능 · 개념 하나는 `explain`」 · 「사람이 `/tutorial`로 부를 때만」을 쓴다
   - 본문 절(이 순서): 대상 잡기 → 읽기 순서와 장(Why · What · How) → 장 꼴 → 렌즈 → 첫 화면과 끝 칸 → 틀과 저장 → 지키는 것 → 범위 · 보고 형식 · 재시도 상한 · 기본값. 내용은 설계서 「10. 상세 설계」의 `skills/tutorial/SKILL.md` 항목과 「8. 상황별 동작」 표를 그대로 옮겨 스킬 글로 쓴다
   - 다른 스킬 규칙은 가리키고 다시 쓰지 않는다:
     - 영역 지도: `${CLAUDE_PLUGIN_ROOT}/skills/explain/references/area-map.md`를 읽고 따른다. 답하는 자리는 장이다
     - How 장 읽기: `${CLAUDE_PLUGIN_ROOT}/skills/how/SKILL.md` 「어떻게 도나」
     - 안 읽은 곳: `${CLAUDE_PLUGIN_ROOT}/skills/how/SKILL.md` 「안 읽은 곳」
     - Why 장 · 결정 카드 근거 찾기: `${CLAUDE_PLUGIN_ROOT}/skills/why/SKILL.md` 검증 모드의 코드 결정 줄
     - 아키텍처 지도: `${CLAUDE_PLUGIN_ROOT}/skills/tutorial/references/arch-map.md`
     - 틀: `${CLAUDE_PLUGIN_ROOT}/skills/tutorial/assets/tutorial-template.html`을 복사해 채움 자리만 채운다(파일은 step 2가 만든다. 이 step에서는 경로만 쓴다)
     - 저장: `python3 "${CLAUDE_PLUGIN_ROOT}/skills/explain/scripts/learn_path.py" new tutorial-<레포 이름>-<learn|portfolio>`. 표준 출력의 경로에만 쓴다(ADR-040 결정 2)
   - 지키는 것(이 스킬에 직접 쓴다): 읽은 코드의 토큰 · 키 · `.env` 값은 이름과 위치만 쓴다 · 코드 조각은 `&` `<` `>` `"` `'`를 HTML 엔티티로 바꾼다 · 출처는 레포 기준 상대 경로이고 홈 경로 · 사람 이름을 넣지 않는다 · 대상 레포는 읽기만 하고 git은 `log` · `show` · `ls-files` · `tag`만 쓴다 · 포트폴리오용 결정 카드의 대안 · 검증은 기록이 없으면 「기록 없음」과 사용자에게 묻는 질문 한 줄로 쓴다
   - 범위 줄: 쓰는 파일은 저장 스크립트가 낸 경로의 HTML 하나다. 보고 형식: `튜토리얼: <경로>` 한 줄(앞에 잡은 대상 · 시작 커밋 · 렌즈 한 줄). 재시도 상한: 저장 스크립트가 0이 아닌 코드로 끝나면 다시 부르지 않고(0회) 오류 한 줄을 알린다. 기본값: 설계서 「10. 상세 설계」 그대로(렌즈를 모르면 학습용 · 장 나누기가 애매하면 3장 · 핵심 요청이 애매하면 Why 장의 중심 동작)
2. 새 파일 `plugins/claude-harness/skills/tutorial/references/arch-map.md`: 설계서 「10. 상세 설계」의 `references/arch-map.md` 항목(범위 · 띠 넷 · 노드 · 연결 표 · 주장 · 지도 아래 줄 · 기본값)을 규칙 글로 쓴다. HTML 꼴은 쓰지 않는다(step 2 틀이 정한다)
3. `plugins/claude-harness/skills/explain/references/area-map.md`: 「쓰는 곳」으로 시작하는 줄 하나만 고쳐, explain 학습용(답하는 자리는 층)에 튜토리얼(답하는 자리는 장)을 더한다. 다른 줄은 한 글자도 바꾸지 않는다
4. `README.md` 스킬 표: `| 슬래시 입구 | [\`absorb\`]…` 줄 바로 뒤에 `tutorial` 한 줄을 더한다. 꼴은 이웃 줄과 같다(링크는 `plugins/claude-harness/skills/tutorial/SKILL.md`). 언제 칸: 레포 하나 전체를 Why → What → How로 읽을 때. 학습용 · 포트폴리오용 HTML을 로컬 폴더에 쌓는다. 부르는 법 칸: `/tutorial` · `/tutorial <레포 경로> 포트폴리오용`

- 글 규칙: 강조어 대신 평이한 문장. 금지보다 할 일. 공개 레포라 사람 이름 · 개인 경로 · 개인 기록 원문을 쓰지 않는다. 라이선스 없는 재료(레포 읽기 책 예제)의 문장을 옮기지 않는다. 설계서의 우리 말로 쓴다
- README와 스킬 폴더는 같은 커밋에 둔다. 따로 두면 `readme-index` 테스트가 README 표 ≠ `ls skills`로 실패한다

## Acceptance Criteria

- 타입 검사 · 빌드: 이 레포 `verify`에 없음
- `verify.$step.test` 통과(`bash hooks/test.sh --since {since}`) — 검증 세션이 판정한다. README 표 · 원칙 경로는 이 묶음의 기존 테스트가 본다
- 가리키기: `grep -c 'skills/explain/references/area-map.md' plugins/claude-harness/skills/tutorial/SKILL.md` · `grep -c 'learn_path.py' …` · `grep -c 'skills/how/SKILL.md' …` · `grep -c 'references/arch-map.md' …` 가 모두 1 이상
- explain 본문 · 학습용 틀 그대로: `git diff --quiet <step 1 시작 sha> -- plugins/claude-harness/skills/explain/SKILL.md plugins/claude-harness/skills/explain/assets plugins/claude-harness/skills/explain/scripts` 종료 0
- `area-map.md`는 한 줄만: `git diff -U0 <step 1 시작 sha> -- plugins/claude-harness/skills/explain/references/area-map.md | grep -cE '^[-+][^-+]'`가 2
- 사람만 부름: `grep -c '^disable-model-invocation: true' plugins/claude-harness/skills/tutorial/SKILL.md`가 1
- tdd: false 이유: 바뀌는 것은 스킬 글 · 규칙 글 · README 한 줄이고, 「필요한 테스트」 (가)~(바)에 드는 동작이 없다(설계서 트랙 결정 tut-no-new-test). 동작은 step 3 실제 환경에서 본다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/tut-2026-12-06/ARCHITECTURE.md` 「경계 · 의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/tut/index.json`의 step 1에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: 위 네 파일 밖을 고쳐야 하면 고치지 않고 검증 세션에 이유를 보내고 멈춘다(특히 explain `SKILL.md` · `assets/` · `scripts/` · `skills/how/**` · `skills/why/**`).
