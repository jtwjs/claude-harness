# ARCHITECTURE: 냄새 지침
<!-- 설계서 지문: 맨 앞 글=5c67120f · 스펙 카드=a6597e7b · 전체 구조=b6e45275 · 가설=18530fa7 · 간단히=e06dec5f · 한 줄 요약=19c12993 · 문제=872281f3 · 맥락=cbbef269 · 고른 안과 버린 안=d435136d · 트레이드오프=72224c06 · 우리 칸=099225b2 · 자세히=6025240d · 목표와 비목표=31de8e83 · 대안 비교=cbe973ef · 상황별 동작=afcd7f1b · 테스트 계획=14c3d31b · 열린 질문과 누가 정하나=a7ea0a3e · 아주 자세히=d9d5794a · 상세 설계=8fecd5a5 · 공통 관심사=a004b101 · 배포와 롤백=b75963b5 -->

## 개요

플러그인 템플릿에 냄새 목록 한 장을 더하고, 그 목록을 가리키는 줄을 규칙 · 장부 · 리뷰 기준 · 까는 스크립트에 단다. 훅 · 머지 가드 · CI는 바뀌지 않는다. (← 전체 구조)

## 계층 배치와 각 층의 책임

```mermaid
flowchart TB
  subgraph 템플릿[플러그인 템플릿]
    F[code-smells.md 새 파일]:::new
    RW[rule-writing.md 예외 줄]:::chg
    FP[functional-programming.md 3줄 줄임 · 표시]:::chg
    ST[스택 규칙 표시]:::chg
    LG[장부 틀 · 채점표 한 줄]:::chg
  end
  subgraph 스크립트[플러그인 스크립트]
    RI[rule_index.py 크기 알림 예외]:::chg
    RL[rule_lay.py 늘 깖]:::chg
  end
  subgraph 글[스킬 · 에이전트 글]
    HI[harness-init 깔 규칙 · 견주지 않음]:::chg
    RC[review-criteria 구조]:::chg
    CR[code-reviewer 회차 · 예외]:::chg
    AG[판정 · 감사 에이전트 model]:::chg
  end
  RL --> F
  RC --> F
  ST -.-> F
  classDef new fill:#dfd
  classDef chg fill:#ffd
```

- 템플릿: 사용자 레포에 깔리는 글. 냄새 목록의 정본은 `code-smells.md` 하나다 (← 4. 고른 안과 버린 안)
- 스크립트: 까는 일(`rule_lay.py`)과 세는 일(`rule_index.py`). 냄새 줄은 규칙 정규식에 안 걸려 판정 · lift 대상이 아니다 (← 맥락)
- 글: 리뷰어가 냄새 목록으로 구조를 본다 (← 4. 고른 안과 버린 안)

## 데이터 흐름

```mermaid
flowchart LR
  A[harness-init] --> B[rule_lay candidates: code-smells.md 늘 ok]
  B --> C[사용자 레포 .claude/rules/code-smells.md]
  C -->|코드 파일 Read · Edit · Write 뒤 nested_memory| D[세션]
  C --> E[code-reviewer: 레포 파일이 있을 때만 냄새로 봄]
```

## 경계 · 의존 방향

- 플러그인 훅 · 스크립트는 개발 쪽 파일을 부르지 않는다(CLAUDE.md 「구조」). 이번 변경도 같다 (← 검증 세션)
- 구현 세션은 냄새 본문을 검증 세션이 `phases/smell-code-smells/` 안에 넘긴 파일에서 옮긴다 (← 검증 세션)

## 상태 관리 규약

해당 없음. 쌓이는 기록이 없다 (← 검증 세션)

## 불변 규칙

- R-1 `code-smells.md`의 머리를 뺀 본문은 확정본 「## 냄새 지침」 절과 글자까지 같다 (← 우리 칸)
- R-2 냄새 줄 꼴(`- id | 이름: 정의`)을 `- **[id]**` 꼴로 바꾸지 않는다. 바꾸면 rule-judge 판정 목록과 lift에 들어간다 (← 4. 고른 안과 버린 안)
- R-3 표시 안의 id는 냄새 36개 id 중 하나다 (← 테스트 계획)
- R-4 공용 함수형 규칙 12줄 중 줄이는 것은 calc-no-side-effect · calc-read-or-write · calc-no-mutation 셋뿐이다. id는 바꾸지 않는다 (← 4. 고른 안과 버린 안)
- R-5 훅 · 머지 가드 · 버전 파일 · sdd 계획 글 · CI · kit 린트 설정을 고치지 않는다 (← 우리 칸)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/templates/.claude/rules/code-smells.md` | 새 파일. 머리 `paths:` · `checked: 2026-12-21` + 확정본 본문 | 10. 상세 설계 |
| `plugins/claude-harness/templates/.claude/rules/rule-writing.md` | 냄새 목록 예외 한 줄 · 표시 꼴 두 가지 | 6. 목표와 비목표 |
| `plugins/claude-harness/scripts/rule_index.py` | 크기 알림에서 `code-smells.md` 이름 하나를 빼는 상수 | 10. 상세 설계 |
| `plugins/claude-harness/scripts/rule_lay.py` | `ALWAYS`에 `code-smells.md` | 4. 고른 안과 버린 안 |
| `plugins/claude-harness/skills/harness-init/SKILL.md` | 「기본 13」의 늘 까는 규칙 줄에 `code-smells.md`, 「규칙 일곱」을 「규칙 여덟」로 | 6. 목표와 비목표 |
| `plugins/claude-harness/skills/harness-init/references/existing-rules.md` | 「견주지 않는 것」 다섯 파일 줄에 `code-smells.md`, 「다섯 파일」을 「여섯 파일」로 | 6. 목표와 비목표 |
| `plugins/claude-harness/templates/.claude/rules/functional-programming.md` | 3줄 줄임 · 표시 | 4. 고른 안과 버린 안 |
| 스택 규칙 파일들(아래 「상세 설계」 표) | 표시 | 4. 고른 안과 버린 안 |
| `plugins/claude-harness/templates/stacks/{be,fe}/ledger/*` | 「냄새 따름」 줄 · 채점표 한 행 | 6. 목표와 비목표 |
| `plugins/claude-harness/skills/sdd/references/review-criteria.md` | 「구조와 성능」의 구조 쪽 | 4. 고른 안과 버린 안 |
| `plugins/claude-harness/agents/code-reviewer.md` | 17줄 예외 · 냄새 등급 · 2회차 · 검증 · 바뀐 파일 없음 · 출력 꼴 | 8. 상황별 동작 |
| `plugins/claude-harness/agents/{rule-judge,rule-auditor,test-reader,incident-judge,ledger-reviewer,web-fact-checker}.md` | `model: inherit` | 4. 고른 안과 버린 안 |

## 요청 하나 따라가기

사용자 레포에서 구현 세션이 `src/order/domain/cancel.ts`를 Read한다 → Claude Code가 `paths:`에 맞는 `code-smells.md`를 Read 결과 뒤에 붙인다(실측 2회) → 같은 파일에 맞는 `functional-programming.md`(머리말에 `(냄새 예외 \`data_class\` · …)`)와 be `domain.md`(calc-decide-inputs 줄에 `(냄새 · 예외 …)`)도 붙는다 → 세션은 `decide`를 데이터 밖 함수로 둔다 → 리뷰에서 code-reviewer가 레포 `code-smells.md`를 읽고 냄새를 본다 (← 8. 상황별 동작)

## 상세 설계

### code-smells.md

```
---
paths: ["**/*.ts", "**/*.tsx", "**/*.js", "**/*.jsx", "**/*.mjs", "**/*.kt", "**/*.py"]
checked: 2026-12-21
---

<확정본 「## 냄새 지침」 절 그대로>
```

본문은 검증 세션이 구현 세션에 파일로 넘긴다(`phases/smell-code-smells/` 안). 레포에 확정본 원본 경로를 쓰지 않는다 (← 검증 세션)

### rule-writing.md 예외 줄

「쓰는 것」 끝에 한 줄: `code-smells.md`는 냄새 목록이다. 줄 꼴 `- id | 이름: 정의`를 지키고 `[id]` 꼴 · 이유 문장 · `enforced:` 옮기기 · 4KB를 걸지 않는다. 다른 규칙이 냄새의 스택판이면 `(냄새 \`<id>\`)`, 냄새와 부딪히지만 이 규칙이 먼저면 `(냄새 예외 \`<id>\`)`를 단다. 장치 칸이 있으면 그 앞, 없으면 줄 끝 (← 10. 상세 설계)

### rule_index.py

`SIZE_LIMIT` 옆에 `SIZE_EXEMPT = ("code-smells.md",)`를 두고 크기 알림 조건에 파일 이름이 이 목록에 없을 때만을 더한다. 줄 정규식은 그대로 (← 10. 상세 설계)

### 공용 함수형 규칙 3줄

id는 그대로, 글은 「냄새 `<id>`의 이 스택판」 + 스택에만 있는 말만 남긴다(구현 세션이 줄인다. 아래는 남길 뜻).

| id | 가리킬 냄새 | 남길 뜻(빼면 안 됨) |
|---|---|---|
| calc-no-side-effect | `side_effects_in_calculation` · `referential_opacity` | 전역 · 설정 · 시각 · 난수는 인자로(시각은 서비스가 `Clock`을 받아 넘김). 바깥일은 값을 돌려받은 쪽이 가장 바깥에서 |
| calc-read-or-write | `query_with_mutation` | 상태를 바꾸는 함수는 결과 요약(결정 · id · 건수)을 돌려줘도 된다. 읽기 DB 분리 · 이벤트 소싱까지 가지 않는다. 이 줄의 표시는 `(냄새 예외 \`query_with_mutation\`)` 하나다(스택판 표시는 달지 않는다. 글이 이미 그 냄새를 가리킨다) |
| calc-no-mutation | `mutable_data` | 받은 값을 직접 바꾸지 않고 복사본을 고쳐 돌려준다. 안쪽 객체까지 |

### 스택판 표시 `(냄새 \`<id>\`)`

감사 짝 목록에서 「애매」를 뺀 것이다. 줄은 규칙 id로 찾는다.

| 냄새 | 규칙 id(파일) |
|---|---|
| mysterious_name | hook-named-by-purpose(fe/hooks) · dep-no-util-name(공용 FP) |
| duplicated_code | hook-extract-when(fe/hooks) · e2e-pom-shared(fe/e2e) |
| mutable_data | calc-no-mutation(공용 FP) · state-copy-update(fe/react-components) |
| shotgun_surgery | contract-generated-types(fe/fsd) |
| insider_trading | dep-public-api · dep-no-sibling-slice(fe/fsd) · react-folder-index(fe/react-components) |
| large_class | react-300-lines(fe/react-components) |
| lazy_element | hook-no-lifecycle(fe/hooks) · domain-model-when(be/domain) |
| primitive_obsession · invariant_outside_data | calc-value-object(공용 FP) |
| loops | calc-one-level(공용 FP) |
| refused_bequest | dep-compose-not-inherit(공용 FP) |
| comments | comment-hidden-only(every-change) |
| side_effects_in_calculation | calc-no-side-effect(공용 FP) · calc-render-pure(fe/react-components) · domain-decide-no-mock(be/domain) |
| referential_opacity | calc-decide-inputs(be/domain) · spring-clock-bean(be/kotlin-spring/spring-domain) · calc-render-pure(fe/react-components) |
| inverted_dependency | dep-domain-pure(be/domain) · nest-domain-pure(be/nestjs) · dep-model-not-ui · dep-down-only(fe/fsd) |
| cyclic_dependency | dep-no-cycle(fe/fsd) |
| leaky_boundary | contract-no-entity · dep-controller-no-repository(be/api) · contract-validate-at-edge(typescript) · next-parse-external(fe/nextjs) · contract-generated-types(fe/fsd) |
| duplicated_source_of_truth | state-server-in-query · state-store-selector(fe/hooks) · next-one-owner(fe/nextjs) · calc-no-derived-effect(fe/react-components) |
| inconsistent_patterns | db-same-role-same-name(be/db) |
| inconsistent_failures | fail-one-error-shape(be/api) · fail-no-fake-success(be/service) · fail-boundary(fe/react-components) |

한 줄에 냄새가 여럿이면 `(냄새 \`a\` · \`b\`)` 하나로 쓴다. 같은 줄에 다른 냄새의 예외도 있으면 `(냄새 \`a\` · 예외 \`b\`)`로 합친다. 같은 냄새가 짝이자 예외인 줄은 예외만 단다. 공용 FP처럼 장치 칸이 없는 줄은 줄 끝에 단다 (← 검증 세션)

### 냄새 예외 표시 `(냄새 예외 \`<id>\`)`

감사 부딪힘 표 10행이다. 부딪히는 글이 규칙 줄이 아니면(머리말 · 목록 줄 · 표 행 · 코드) 표 · 코드에는 달지 않고 그 글이 속한 규칙 줄이나 목록 줄 끝에 단다.

| 냄새 | 달 자리 |
|---|---|
| data_class · feature_envy | 공용 FP 머리말 「목표는 바깥일을 … 떼어 놓는 것이다」 줄 · calc-decide-inputs(be/domain) · be/kotlin-spring/spring-domain 「도메인 모델은 `val`만 있는 `data class`」 목록 줄 · nest-domain-pure(be/nestjs, `decide` 코드 블록 대신) |
| repeated_switches | spring-when-decision · nest-switch-decision · fail-reject-4xx(be/domain) |
| inconsistent_failures | fail-value-or-throw(be/domain) |
| leaky_boundary | fe/fsd 「위 레이어는 아래 레이어를 건너뛰어 써도 된다」 줄 · domain-model-when · domain-read-direct(be/domain) |
| referential_opacity | domain-no-fp-library(be/domain) · 공용 FP 머리말(위와 같은 줄) |
| duplicated_code | dep-share-at-third(공용 FP) |
| global_data | state-place-ladder · state-store-place(fe/hooks) |
| inconsistent_patterns · leftover_code | react-one-folder · react-folder-outside(fe/react-components) · db-version-timestamp(be/db) |
| mutable_data · data_class | domain-one-mapping · domain-model-when(be/domain) · be/kotlin-spring/spring-domain 「엔티티는 JPA 사정대로 가변」 목록 줄 |
| query_with_mutation | calc-read-or-write(공용 FP) |

감사에서 「애매」로 적힌 짝 · 부딪힘(6건)과 냄새 목록 안끼리의 부딪힘(duplicated_code ↔ flag_driven_generality, 달 규칙 줄이 없음)은 표시하지 않고 PR 본문에 목록으로 남긴다. 위 10행은 감사가 「애매」를 붙이지 않은 부딪힘 전부다 (← 8. 상황별 동작)

### 장부 · 채점표

- `be/ledger/backend.md` 「공통 처리」: `냄새 따름: inconsistent_failures · inconsistent_patterns`
- `be/ledger/backend-ops.md` 「실패를 실패로」: `냄새 따름: inconsistent_failures`
- `fe/ledger/frontend.md` 「서버 데이터와 폼」: `냄새 따름: inconsistent_failures` · 「화면 구조」: `냄새 따름: inconsistent_patterns`
- `be/ledger/checkpoints.md` · `fe/ledger/checkpoints.md`에 한 행: `| 같은 종류의 일(오류 · 응답 꼴 · 데이터 불러오기)의 모양이 한 칸에 정해졌고, 두 모양이 섞여 있지 않다 | 장부 칸: 「냄새 따름」 줄이 있는 묶음 |`

### review-criteria.md 「구조와 성능」

구조 쪽 네 줄(책임 분리 · 중복 · 결합 · 복잡도 · 추상화 수준 혼재 · 모듈 깊이)을 지우고 아래로 바꾼다. 「표면 지적 + 안전한 방향 · 안전망 테스트 유무」 줄과 성능 원칙 줄은 둔다.

- 구조는 레포 `.claude/rules/code-smells.md`의 냄새 목록으로 본다. 파일이 없으면 구조 냄새를 보지 않는다
- 지적마다 냄새 id · 「이렇게 써라」 고칠 꼴 한 줄 · 그 냄새의 스택판 규칙 id(실린 규칙에 `(냄새 \`<id>\`)`가 있으면)를 쓴다
- 규칙 줄에 `(냄새 예외 \`<id>\`)`가 있으면 그 규칙대로 쓴 코드는 그 냄새로 보지 않는다
- 「정확성과 보안」의 불변성 · 부수효과에도 걸리면, 값이 틀어지는 것을 돌려서 보였을 때(확신 4단계) 정확성으로, 아니면 냄새로 낸다
- 등급은 🟡까지다. 회차는 code-reviewer 글이 정한다 (← 8. 상황별 동작)

### code-reviewer.md

- 17줄 「그 밖의 글로 된 규칙은 rule-judge가 보니 내지 않는다. testing.md는 예외」에 `code-smells.md`를 예외로 더한다(기준 「구조와 성능」이 보라고 한 것이라 본다)
- 「2회차부터」에 한 줄: 새 냄새는 번호 없는 🟢로만 낸다. 앞 회차 냄새 번호는 고쳐졌을 때만 `resolved`에 넣는다(안 고쳐졌으면 그대로 둔다. 사람이 빼라고 하면 `DECIDED`로 닫힌다)
- 「검증 역할」 · 「바뀐 파일이 없을 때」에 같은 뜻 한 줄씩: 새 냄새는 번호 없는 🟢
- 출력 꼴 「각 항목」: 냄새 지적은 등급 바로 뒤에 `냄새 <id>`를 쓴다(남은 지적 글이 200자로 잘려도 남게, `hooks/lib/review_status.py:94`)
- 결과 줄 `resolved`의 정의(104줄)는 고치지 않는다 (← 9. 열린 질문 5 답)

## 공통 관심사

- 보안 · 개인정보: 공개 레포라 표시 · 줄인 글에 사람 이름 · 개인 경로 · 개인 기록 글을 쓰지 않는다. 확정본에는 없다(확인함) (← 11. 공통 관심사)
- 운영 · 비용: 코드 파일을 만지는 세션마다 냄새 파일 약 6KB가 실린다. 공용 함수형 규칙 · 스택 규칙은 표시만큼 커진다 (← 11. 공통 관심사)
- 남는 빈틈: 새 코드 파일 첫 Write는 쓴 뒤에 목록이 실린다(실측 4회). 다음 작업 흐름 트랙이 메운다 (← 맥락)

## 테스트 전략

테스트 코드는 쓰지 않는다(ADR-072). 수용 조건은 grep · `diff` · `rule_index.py --template check` · `rule_lay.py` 실행 · `claude -p` 실측(남은 1회) · `bash scripts/local-verify.sh`로 확인한다 (← 우리 칸)

## 배포와 롤백

- 배포: PR 머지 뒤 지휘가 버전을 올리고 릴리스한다. 이 트랙은 버전 파일을 고치지 않는다 (← 우리 칸)
- 롤백: PR 하나를 되돌리면 템플릿 · 스크립트는 원래대로다. 이미 깐 사용자 레포의 `code-smells.md`는 남는다. 업그레이드 갈래의 파일 단위 비교에 보이고 사용자가 고른다(추정) (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 기술 결정

- 판정 · 감사 에이전트 모델: rule-judge · rule-auditor · test-reader · incident-judge · ledger-reviewer · web-fact-checker의 `model:`을 `inherit`로. 파일마다 한 줄이라 되돌리기 쉽다. 결정 주체: 지휘(사용자 운영 규칙 「리뷰는 내가 쓰는 모델로」) (← 4. 고른 안과 버린 안)
- 크기 예외를 이름 상수로: 「`[id]` 없는 파일」로 가르면 다른 설명 파일도 빠진다. 결정 주체: 검증 세션 (← 검증 세션)
