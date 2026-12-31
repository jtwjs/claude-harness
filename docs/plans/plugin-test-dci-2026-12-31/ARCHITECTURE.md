# ARCHITECTURE: 테스트 세 층 (describe · context · it)
<!-- 설계서 지문: 맨 앞 글=aee7c560 · 기준선=21f007f2 · 추정 모음=601f1d2b · 스펙 카드=c483a7fb · 전체 구조=6e8b3d70 · 가설=beefbecc · 간단히=e06dec5f · 한 줄 요약=a48bbd9e · 문제=03345b87 · 맥락=c68f277e · 고른 안과 버린 안=91acb480 · 트레이드오프=17211485 · 우리 칸=419fd455 · 자세히=6025240d · 목표와 비목표=725e3d86 · 대안 비교=8639bc03 · 상황별 동작=1800dc90 · 테스트 계획=dd96bc2d · 열린 질문과 누가 정하나=0b56d2f9 · 아주 자세히=d9d5794a · 상세 설계=548707b6 · 공통 관심사=11caabc2 · 배포와 롤백=5e1f4587 -->

## 개요

린트 규칙 셋이 든 파일 하나를 플러그인 틀에 두고, 웹 kit 셋이 글자까지 같은 사본을 가진다. kit 없이 까는 레포에는 `harness-init`이 같은 파일을 복사한다. 규칙 글은 `testing.md`가 정본이다. (← 전체 구조)

## 계층 배치와 각 층의 책임

```mermaid
flowchart TB
  subgraph 플러그인
    T[templates/eslint-rules/test-layers.mjs ★]
    G[templates/.claude/rules/testing.md ★]
    H[skills/harness-init ★]
    I[scripts/rule_index.py ★]
  end
  subgraph 개발쪽
    K[웹 kit 셋: 사본 · 별명 · 설정 ★]
    C[scripts/front-kits-check.py ★]
  end
  R[깔린 레포]
  T -->|같은 글자| K
  C -->|견준다| T
  C -->|견준다| K
  H -->|복사하고 잇는다| R
  G --> R
  I -->|켜졌는지 읽는다| R
```

- 틀의 린트 규칙 파일: 이름을 읽고 막을지 정한다. 레포마다 다른 것은 옵션으로만 받는다. (← 4. 고른 안과 버린 안)
- `harness-init`: 물을 것을 묻고, 복사하고, 레포의 린트 설정에 잇고, 옛 위반을 묶는다. (← 8. 상황별 동작)
- `rule_index.py`: 규칙이 그 레포에서 켜져 있는지 낸다. (← 맥락)
- `front-kits-check.py`: 틀과 kit 셋의 린트 규칙 파일이 같은지 본다. (← 테스트 계획)

## 데이터 흐름

요청 하나 따라가기: 테스트 파일 하나가 린트를 지나는 길이다.

```mermaid
flowchart LR
  F[테스트 파일] --> E{E2E인가<br/>playwright 또는 e2e 폴더}
  E -- 예 --> P[보지 않는다]
  E -- 아니오 --> N[부른 이름을 원래 이름으로 푼다 ★]
  N --> O1[test인가 ★]
  N --> O2[describe 이름의 끝말 ★]
  N --> O3[context 밖 it 이름의 끝말 ★]
  O1 & O2 & O3 --> M[오류 글: 고치는 법]
```

## 경계 · 의존 방향

- 린트 규칙 파일은 아무것도 불러오지 않는다. 파일 하나로 돌아야 kit과 깔린 레포에 그대로 들어간다. (← 5. 트레이드오프)
- 플러그인은 kit을 불러오지 않는다. 틀이 정본이고 kit이 사본이다. (← 전체 구조)
- 별명 파일은 테스트 도구만 가져온다. 화면은 Vitest, `bun:test` 서버는 `bun:test`다. (← 맥락)

## 상태 관리 규약

- 깔린 레포의 상태는 묶음 파일 `eslint-suppressions.json` 하나다. 커밋한다. (← 11. 공통 관심사)
- 새 설정 키를 만들지 않는다. `test.bddAlias`는 틀에서 없애고, 이미 깐 레포에 남은 값은 읽지 않는다. (← 4. 고른 안과 버린 안)

## 불변 규칙

- R-1 상황이 없는 테스트는 `context` 없이도 통과한다. 층이 있는지는 보지 않는다. (← 4. 고른 안과 버린 안)
- R-2 E2E는 세 규칙이 모두 보지 않는다. (← 우리 칸)
- R-3 새 규칙은 `no-restricted-syntax`에 더하지 않는다. 접두 금지는 그대로 켜져 있고 `context`의 이름도 본다. (← 4. 고른 안과 버린 안)
- R-4 틀과 kit 셋의 린트 규칙 파일은 글자까지 같다. (← 테스트 계획)
- R-5 규칙에서 빼는 파일은 린트 설정의 파일 목록이 아니라 규칙의 옵션으로 뺀다. (← 4. 고른 안과 버린 안)
- R-6 승인한 규칙 글자를 바꿔야 하면 멈추고 옛 글과 새 글을 나란히 지휘에 보낸다. (← 검증 세션)
- R-7 kit의 의존성 판을 올리지 않고, Kotlin 린트를 만들지 않고, harness-studio를 고치지 않는다. (← 우리 칸)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/templates/eslint-rules/test-layers.mjs` | 새로. 규칙 셋 | ← 4. 고른 안과 버린 안 |
| `kits/react-vite` · `kits/fullstack/apps/web`의 `eslint-rules/test-layers.js` · `index.js` · `eslint.config.js` | 사본, 등록, 켜기, 접두 금지에 `context` | ← 8. 상황별 동작 |
| `kits/nextjs`의 `eslint-rules/test-layers.mjs` · `index.mjs` · `eslint.config.mjs` | 위와 같다 | ← 8. 상황별 동작 |
| 웹 kit 셋의 `src/shared/test/bdd.ts` | 새로. 별명 | ← 10. 상세 설계 |
| 웹 kit 셋의 `src/**/*.test.*` · `eslint-rules/*.test.*` | 걸리는 이름을 고치고 규칙 시험을 더한다 | ← 테스트 계획 |
| `scripts/front-kits-check.py` · `.github/workflows/kits.yml` | 린트 규칙 파일 넷 견주기. 틀이 바뀌어도 kit CI가 돌게 경로를 더한다 | ← 검증 세션 |
| `plugins/claude-harness/scripts/rule_index.py` | `Verify.app_of` | ← 10. 상세 설계 |
| `templates/.claude/rules/testing.md` · `templates/.claude/harness.json` · `templates/stacks/be/kotlin-spring/pack.md` | 승인한 글자 | ← 10. 상세 설계 |
| `skills/harness-init/SKILL.md` | 2-b · 업그레이드 표 · 옛 디자인 장부 4 | ← 10. 상세 설계 |
| `templates/stacks/fe/rules/fsd.md` · `testing-fe.md` · `templates/stacks/fe/references/react-ui.md` | 승인한 글자 | ← 10. 상세 설계 |
| `skills/sdd/SKILL.md` · `references/design-brief.md` · `design-critique.md` · `design-reconcile.md` | 캔버스 탭 글 | ← 10. 상세 설계 |
| Kotlin kit 둘의 `ArticleApiTest.kt` | 상황이 섞인 두 테스트를 `@Nested`로 | ← 테스트 계획 |

## 상세 설계

린트 규칙 파일

- 내보내는 것: `testItOnly` · `testDescribeTarget` · `testConditionInContext`. 레포의 `local` 플러그인에 `test-it-only` · `test-describe-target` · `test-condition-in-context`로 올린다. (← 10. 상세 설계)
- 옵션은 `e2eFolders` 하나다. 기본값은 `e2e`이고 세 규칙이 다 읽는다. 린트를 돌리는 폴더에서 잰 상대 경로의 폴더 이름과 통째로 견준다. (← 9. 열린 질문과 누가 정하나)
- 켜는 자리: `**/*.{test,spec}.{ts,tsx}`. (← 10. 상세 설계)
- 이름 풀기: 가져올 때 이름을 바꿨으면 원래 이름으로 본다. 가져오지 않은 전역 이름도 본다. 부르는 이름이 `context`면 무엇에서 왔든 상황 층이다. (← 8. 상황별 동작)
- 부르는 꼴: `it(…)` · `it.skip(…)` · `it.each(…)(…)` · `` it.each`…`(…) ``. `test`와 `describe` · `context`도 같다. (← 8. 상황별 동작)
- `context` 안인지는 위로 올라가며 `context` 부름이 하나라도 있는지로 본다. (← 8. 상황별 동작)
- 이름의 글자: 글자 값과 템플릿 글자의 아는 부분만 본다. 변수뿐이면 통과다. (← 8. 상황별 동작)

끝말 판정

| 꼴 | 판정 | 출처 |
|---|---|---|
| 낱말이 「면」으로 끝난다 | 상황 | ← 8. 상황별 동작 |
| 「화면 · 장면 · 측면 · 표면 · 정면 · 전면 · 평면 · 단면 · 도면 · 국면 · 방면 · 양면 · 벽면 · 후면 · 반면」으로 끝난다 | 아님 | ← 맥락 |
| 「…면 안 된다」 | 아님 | ← 8. 상황별 동작 |
| 받침 ㄹ 뒤의 「때」. 뒤에 「에 · 에는 · 에만 · 에도 · 엔 · 는 · 만 · 도」가 붙어도 | 상황 | ← 8. 상황별 동작 |
| 받침 ㄴ이나 ㄹ 뒤의 「경우」. 붙는 말은 위와 같다 | 상황 | ← 8. 상황별 동작 |
| 「때마다 · 때까지 · 때부터 · …면서 · 모든 경우 · 어떤 경우」 | 아님 | ← 8. 상황별 동작 |

- `describe`는 이름의 맨 끝만 「경우」와 「때」로 본다. 「…면」은 보지 않는다. (← 4. 고른 안과 버린 안)
- `context` 밖의 `it`은 이름 안 어디든 본다. `it.each`의 이름은 보지 않는다. (← 4. 고른 안과 버린 안)

오류 글

- 상황이 섞인 `it`: 「상황을 context로 빼고 it에는 결과만 남긴다」와 별명 파일. (← 8. 상황별 동작)
- 스펙의 `test`: `it`으로 바꾸거나, E2E면 옵션 `e2eFolders`에 폴더를 더한다. (← 8. 상황별 동작)

모노레포 판정

- `Verify.app_of`: 팩 루트에 들면 지금처럼 그 앱이다. 안 들고 `verify`가 루트 명령 하나면 `"."`이다. 앱별 꼴이면 `verify`에 적힌 앱 폴더에서 찾고, 없으면 지금처럼 `None`이다. (← 10. 상세 설계)
- `app_of`를 부르는 곳이 일곱이다. Kotlin 테스트를 앱마다 모으는 자리와 앱 밖 파일을 거르는 자리가 바뀐 값으로도 맞는지 본다. (← 검증 세션)

## 공통 관심사

- 보안: 권한과 비밀값을 건드리지 않는다. 공개 레포라 다른 레포는 이름과 PR 번호까지만 쓴다. (← 11. 공통 관심사)
- 비용: 깔린 레포의 린트가 테스트 파일마다 이름만 읽는다. 형 정보를 쓰지 않는다. (← 검증 세션)

## 테스트 전략

- 이 레포에는 새 테스트를 쓰지 않는다. 규칙 시험은 kit의 `eslint-rules/`에 두고 kit CI가 돌린다. (← 검증 세션)
- 실제 위반 파일을 화면 kit과 임시 서버 레포에 넣어 실패와 통과를 본다. (← 테스트 계획)
- 설치와 업그레이드 글은 새 맥락 에이전트가 따라 해 본다. (← 테스트 계획)

## 배포와 롤백

- 순서: 이 PR을 머지한다 → kit CI가 초록이면 지휘가 `kits-v` 태그를 올린다 → 새 레포가 받는다. (← 12. 배포와 롤백)
- 되돌리기: PR을 되돌리면 틀과 kit이 돌아간다. 이미 깐 레포는 린트 설정에서 세 규칙을 끄면 된다. (← 12. 배포와 롤백)

## ADR에 쓰지 않은 기술 결정

- 린트의 꼴 · E2E 폴더를 빼는 자리 · 모노레포에서 앱 밖 파일의 판정: PR 하나로 되돌린다. 트랙이 정했다. (← 4. 고른 안과 버린 안)
- E2E를 빼는 법 · 상황 층으로 세는 것 · `describe`에 쓴 조건 · 표로 쓴 테스트 · 이름의 접두 금지 · 보는 확장자 · 별명 설정 칸: 규칙 파일이나 틀 하나를 고치면 된다. 지휘가 정했다. (← 4. 고른 안과 버린 안)
