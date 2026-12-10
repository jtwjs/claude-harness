# Step 1: page-api-script

## 읽어야 할 파일

- CLAUDE.md, `docs/tpf-2026-12-10/PRD.md`(AC-1~4) · `ARCHITECTURE.md` · `DESIGN-DOC.md` 「10. 상세 설계」의 `page_api.py` 절(부르는 꼴 · 출력 · 종료 · 순서 · 가져온 곳 풀기 · 배럴 · 8할 · 연관)
- `plugins/claude-harness/skills/tutorial/references/page-map.md` 「연관 페이지 찾기」 1~10(스크립트가 옮길 규칙의 정본, ADR-050 D3)
- 따라야 할 꼴: `plugins/claude-harness/skills/explain/scripts/learn_path.py`(독스트링에 Usage · Exit · stderr 한 줄 이유, 표준 라이브러리만)
- 검증 세션이 넘긴 테스트 `hooks/tests/tutorial-page-api.sh`

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-4 — 연관 페이지를 에이전트가 새로 짠 스크립트 대신 같은 기준의 스크립트로 찾게 한다

## 작업

1. `plugins/claude-harness/skills/tutorial/scripts/page_api.py`를 새로 만든다. 파이썬 3 표준 라이브러리만 쓴다. 실행 비트를 준다.
2. 부르는 꼴 · 출력 JSON 꼴 · 종료 코드는 `DESIGN-DOC.md` 「10. 상세 설계」 그대로다. 독스트링 첫머리에 Usage · 출력 꼴 · Exit를 적는다.
3. 글 읽기: 주석(`//` · `/* */`)을 빈칸으로 바꾼 글에서 가져오기 · 내보내기 · 최상위 정의를 읽는다. 문자열(`'…'` · `"…"` · 템플릿 글자의 글 부분, `${…}` 안은 남김)까지 빈칸으로 바꾼 글에서 이름을 센다. 줄바꿈은 지켜 줄 번호가 원본과 같게 한다.
4. 가져오기 꼴: `import X from` · `import { A, B as C, default as D } from` · `import * as NS from` · `import X, { A } from` · `import X, * as NS from`. `import type`은 건너뛴다.
5. 최상위 정의 꼴: `function N` · `async function N` · `class N` · `const|let|var N =`(앞에 `export` 있어도) · `export default function N?` · `export default class N?` · `export default N` · `export default <식>`. 정의 본문 끝은 괄호 짝(`()` `[]` `{}`)으로 찾는다. `function` · `class`는 첫 `{`의 짝까지, `const` 꼴은 깊이 0에서 `;` 또는 다음 최상위 문장(줄 머리 `export` `import` `const` `let` `var` `function` `class` `async` `type` `interface`)까지다.
6. 지킬 규칙(ADR-050 D3를 옮긴 것):
   - 같은 파일의 다른 내보내기는 따라가지 않는다. 가져온 이름이 정의된 본문만 본다. 같은 파일 안에서 그 본문이 부르는 최상위 도우미는 따라간다.
   - 주석 · 문자열 속 글자는 이름이 아니다.
   - `.` 뒤 이름(속성)은 따라가지 않는다. `import * as NS`의 `NS.이름`만 그 이름으로 따라간다.
   - 페이지 파일의 `X.getLayout = …` 문장은 시작 본문에서 뺀다. `--skip` 이름은 따라가지 않는다.
   - 가져오기 · 내보내기 문장(`import … from` · `export … from` · `export { … }`)은 본문이 아니다. 그 줄의 이름은 따라가지도, `line`으로 잡지도 않는다.
   - 정의 본문에 요청 클라이언트 호출이 있으면 그 정의가 API 함수이고 더 따라가지 않는다. 값이 `<이름>.create(…)`이고 `<이름>`이 `axios` · `ky` 또는 `--client` 이름인 정의는 클라이언트 인스턴스다(API 함수가 아니다). 그 인스턴스를 부르는 정의가 API 함수다.
   - API의 `line`은 이 페이지 쪽 사슬에서 그 API 함수 이름이 처음 나온 줄(부르는 쪽 줄)이다.
   - 깊이를 끊지 않는다. 같은 (파일, 이름)은 페이지마다 한 번만 본다.
7. 안전(바꾸지 않는 규칙):
   - 확장자가 `.ts` `.tsx` `.js` `.jsx` `.mjs` `.cjs`인 파일과 `tsconfig.json` · `jsconfig.json`만 연다. `.env*`는 열지 않는다.
   - 풀린 경로를 링크까지 푼 실제 경로가 레포 루트(실제 경로) 밖이면 열지 않고 `unresolved`에 `가져오는 파일: 가져온 곳`으로 낸다.
   - 출력 경로는 모두 레포 기준 상대 경로다. 절대 경로 · 홈 경로를 내지 않는다.
   - 어떤 파일도 쓰지 않는다.
8. tsconfig/jsconfig는 주석 · 끝 쉼표를 지우고 읽는다. 못 읽으면 별칭 없이 간다. `extends`는 따라가지 않는다.

## Acceptance Criteria

- `bash hooks/test.sh --since <step 1 시작 sha>` 통과 — 검증 세션이 판정한다(`tests_unchanged.py` · `tests_pass.py`)
- 엣지 5축:
  - 빈 값·경계: `page_api_alias_barrel_namespace_common_layout`(다섯 페이지 중 다섯 = 8할 경계 위, 두 페이지 = 아래)
  - 비정상 입력: `page_api_outside_root_not_read`
  - 실패 경로: 해당 없음: 사용법 오류(종료 2)는 레포 「필요한 테스트」 (가)~(바)에 들지 않는다
  - 상태 전이: 해당 없음: 상태를 남기지 않는다
  - 동시성: 해당 없음: 한 번 실행하고 끝난다
- 그 밖 테스트 이름: `page_api_same_file_other_export_not_followed`(AC-1) · `page_api_string_comment_names_ignored`(AC-2)

## 검증 절차

1. 검증 세션이 위 AC 명령과 판정 스크립트 둘을 돌린다. 구현 세션은 테스트를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다.
2. `ARCHITECTURE.md` 경계 대조: 개발 쪽 파일을 불러오지 않음 · 쓰는 파일 0.
3. 결과는 검증 세션이 `phases/tpf/index.json` step 1에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 스킬 글(SKILL.md · page-map.md)은 고치지 않는다(step 3 몫). 견본 레포 이름 · 경로를 코드 · 주석에 쓰지 않는다.
