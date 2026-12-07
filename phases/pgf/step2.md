# Step 2: skill-text

## 읽어야 할 파일

- CLAUDE.md, docs/pgf-2026-12-07/PRD.md · ARCHITECTURE.md · ADR.md(ADR-050)
- docs/pgf-2026-12-07/DESIGN-DOC.md 「8. 상황별 동작」 · 「10. 상세 설계」
- plugins/claude-harness/skills/tutorial/SKILL.md (전체, 고칠 파일)
- plugins/claude-harness/skills/tutorial/references/page-map.md (step 1 결과. 이 스킬이 가리킬 규칙)
- 이 동작을 단언하는 기존 자동 테스트: README 스킬 표와 `ls skills`를 맞추는 `hooks/tests/readme-index.sh`만 걸린다. 스킬 이름 · 폴더 · 설명 첫 문장을 바꾸지 않아 영향 없음(검증 세션 확인)

## 의도

- 채우는 수용 조건: AC-7(앱 화면이 없으면 두지 않는다는 줄) — 그리고 AC-1 · AC-2 · AC-3이 결과에 나오게 하는 스킬 글. 결과 확인은 step 4

## 작업

한 파일만 고친다: `plugins/claude-harness/skills/tutorial/SKILL.md`. 더하기만 하고, 지금 글의 뜻은 바꾸지 않는다. frontmatter(`description` · `argument-hint`)는 고치지 않는다. 글은 평이한 문장으로, 한 문장에 사실 하나.

1. 「읽기 순서와 장」 첫 단락(장 수 · 순서 줄) 바로 뒤에 한 단락을 더한다
   - 레포에 앱 화면(페이지 폴더 · 앱 폴더 · 라우트 설정)이 있으면 큰 그림 장 바로 다음 장을 페이지 지도 장으로 둔다. 페이지 지도 장은 What 장의 한 종류라 장 순서는 그대로다(하네스 레포 ADR-050)
   - 앱 화면이 없으면 페이지 지도 장을 두지 않는다(이 문장을 글자 그대로 넣는다)
2. 같은 절의 불렛 목록에서 「큰 그림(2장)」 불렛과 「What」 불렛 사이에 불렛 하나를 더한다
   - `- **페이지 지도(What의 첫 장, 앱 화면이 있을 때)**: 페이지마다 이어지는 흐름 · 다루는 기능 · 불러 쓰는 코드 · 연관 페이지(같은 API를 부르는 다른 페이지)를 쓴다. 규칙은 `${CLAUDE_PLUGIN_ROOT}/skills/tutorial/references/page-map.md`를 읽고 따른다.`
3. 끝 기준 줄 끝에 한 문장을 더한다: 「앱 화면이 있으면 3장이 페이지 지도 장이고, 셈에 드는 페이지가 모두 페이지 흐름 그림에 나온다.」
4. 「장 꼴」 3번(중심 사례 · 아키텍처 지도 · 요청 추적)에 「페이지 흐름 그림 → 묶음마다 페이지 표 2단(페이지 지도 장)」을 더한다. 페이지 지도 장은 안쪽 동작 대신 묶음 2단 화면을 둔다는 것을 4번 괄호에 「(큰 그림 장 · 페이지 지도 장은 두지 않는다)」로 고쳐 적는다. 이 괄호 고침만 기존 글을 바꾸는 자리다(뜻은 더하기: 안쪽 동작을 두지 않는 장 하나가 늘어남)
5. 「장 꼴」의 멈춤 · 자람 표 「멈춘 그림」 행 「쓰는 곳」 칸에 「페이지 흐름 그림」을 더한다
6. 「첫 화면과 끝 칸」 · 「렌즈」 · 「틀과 저장」 · 「지키는 것」 · 범위 · 보고 형식 · 재시도 상한은 고치지 않는다. 기본값 줄 끝에 한 문장을 더한다: 「앱 화면이 있는지 애매하면(라우트 설정이 한 곳에 없다) 페이지 지도 장을 두지 않고 「안 읽은 곳」에 이유 한 줄을 쓴다.」

## Acceptance Criteria

- 타입 검사 · 빌드: 이 레포 `verify`에 없음
- `verify.$step.test` 통과(`bash hooks/test.sh --since {since}`) — 검증 세션이 판정한다
- 앱 화면 없음 줄: `grep -c '앱 화면이 없으면 페이지 지도 장을 두지 않는다' plugins/claude-harness/skills/tutorial/SKILL.md` 가 1
- 규칙 가리키기: `grep -c 'skills/tutorial/references/page-map.md'` 가 1
- 새 글: `grep -c '페이지 지도'` ≥ 5 · `grep -c '하네스 레포 ADR-050'` ≥ 1 · `grep -c '같은 API'` ≥ 1 · `grep -c '페이지 흐름 그림'` ≥ 2
- ADR 번호 줄마다 앞에 「하네스 레포」: `grep -n 'ADR-0' plugins/claude-harness/skills/tutorial/SKILL.md` 줄마다 「하네스 레포 ADR-」
- frontmatter 그대로: `git diff <step 2 시작 sha> -- plugins/claude-harness/skills/tutorial/SKILL.md | grep -cE '^[-+](description|argument-hint|name):'` 가 0
- 지운 줄은 「장 꼴」 4번 괄호 한 줄뿐: `git diff <step 2 시작 sha> -- plugins/claude-harness/skills/tutorial/SKILL.md | grep -c '^-[^-]'` ≤ 3 (끝 기준 줄 · 3번 · 4번 · 표 행처럼 한 줄 안에 더하면 그 줄이 지운 줄로도 잡혀서 상한을 그 수로 둔다. 검증 세션이 지운 줄마다 뜻이 더하기인지 본다)
- 범위: `git diff --name-only <step 2 시작 sha>` 가 SKILL.md 하나뿐
- tdd: false 이유: 스킬 글이고 「필요한 테스트」에 드는 동작이 없다. 글대로 결과가 나오는지는 step 4 실제 환경에서 본다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/pgf-2026-12-07/ARCHITECTURE.md` 「코드 지도」 SKILL.md 줄 · 「불변 규칙」(장 순서 그대로).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/pgf/index.json`의 step 2에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: 튜토리얼 틀 · `arch-map.md` · `area-map.md` · `page-map.md`를 고쳐야 하면 고치지 않고 검증 세션에 이유를 보내고 멈춘다. 지금 글의 뜻을 바꿔야 하면(더하기가 아니면) 멈춘다.
