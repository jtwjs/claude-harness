# 줄 지도: 규칙 글이 어디로 갔나

기준은 `9e372422`의 템플릿이다. 줄 번호는 그 커밋의 것이다. 빈 줄과 머리의 `---`는 세지 않는다.

- **같음**: 뜻이 같다. 말만 줄였거나 id와 이유를 붙였다
- **바뀜**: 지킬 것이나 강도가 달라졌다
- **설명으로**: 규칙이 아니라 설명이라 `references/`로 내렸다. 자동으로 실리지 않는다
- **뺌**: 새 글에 없다. 까닭을 적는다

「참고/이름」은 `references/` 아래 파일이다. 깔면 `.claude/references/`로 간다.

## 뜻이 바뀐 것만 모음

| 옛 자리 | 무엇이 바뀌나 | 근거 |
|---|---|---|
| `fsd.md:90` · `react-components.md:21` · `functional-programming.md:38` | 공용으로 올리는 때가 「3곳째」 하나가 된다. 「2곳째에서 보고」와 「2~3곳」이 없어진다 | 설계서 2절 |
| `functional-programming.md:37` | 실패 먼저 빠져나가기가 권함이 된다 | 부록 A |
| `functional-programming.md:87` | 추상화 수준 안 섞기가 권함이 된다 | 부록 A |
| `functional-programming.md:77` | 실패를 값으로 먼저 보기가 권함이 된다 | 트랙이 정함. 「먼저 본다」는 지켰나 · 어겼나로 답이 안 나온다. 백엔드는 `domain.md`의 `fail-value-or-throw`가 꼭 지킬 것으로 남는다 |
| `typescript.md:11` · `:12` · `:28` | `type`과 `interface` 고르기, 널 덮지 않기가 권함이 된다 | 부록 A |
| `api.md:28` | 요청 파일 하나 남기기가 권함이 된다 | 부록 A |
| `hooks.md:11` · `:33`, `react-components.md:19`, `nextjs.md:53` · `:54` | 「(제안)」이 「(권함)」이 된다. `memo` 줄도 권함이 된다 | 설계서 3절, 부록 A |
| `react-components.md:15` · `:58` | Next는 `nextjs.md`를 따른다는 예외가 붙는다 | 설계서 2절 |

## 거의 안 바뀐 파일

| 파일 | 바뀐 것 |
|---|---|
| `every-change.md` · `non-obvious-patterns.md` | 없음 |
| `promotion.md` | 머리에 `checked`만 더함 |
| `rule-writing.md` | 더하기만 함: 「장치를 적는 꼴」 · 「머리 칸」 절과 `(사람)`. 옛 줄 둘(장치 이름 적기 · 권함)은 말을 더 자세히 씀 |
| `secrets.md` | 새 파일. 줄은 모두 다른 파일에서 왔다 |

## .claude/rules/functional-programming.md

`paths:` 그대로.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2 | 머리 | 같음 |
| 5-9 | 첫 문단 · 참고/functional-design 「고르는 표」 | 설명으로 |
| 11-18 | 참고/functional-design 「고르는 표」 | 설명으로 |
| 20 | `dep-compose-not-inherit` | 같음 |
| 22-29 | 참고/functional-design 「층」. 파일 이름에 `Util`을 안 쓰는 것은 `dep-no-util-name` | 설명으로 |
| 31 | 참고/functional-design 「층」 | 설명으로 |
| 33 | 참고/functional-design 「층」의 스택별 표 | 설명으로 |
| 35 | `calc-no-di-for-pure` · `calc-no-side-effect` | 같음 |
| 36 | `calc-read-or-write`. DB를 나누지 않는다는 말은 참고/functional-design | 같음 |
| 37 | `calc-early-return` (권함) | 바뀜: 권함이 됐다 |
| 38 | `dep-share-at-third` | 바뀜: 「3곳 이상」이 「세 곳째」로 맞춰졌다. 뜻은 같다 |
| 39-41 | `calc-named-callback` | 같음 |
| 43-45 | 첫 문단 | 같음 |
| 47-56 | 첫 문단. 액션 · 계산 · 데이터 표는 참고/functional-design 「층」의 만드는 순서로 | 설명으로 |
| 58 | 참고/functional-design 「층」 | 설명으로 |
| 60-62 | `calc-no-side-effect` | 같음 |
| 64-71 | `calc-no-side-effect` | 같음 |
| 73-77 | `fail-value-first` (권함) | 바뀜: 권함이 됐다 |
| 79-83 | `calc-no-mutation` | 같음 |
| 85-87 | `calc-one-level` (권함) | 바뀜: 권함이 됐다 |
| 89 | 참고/functional-design 「층」 | 설명으로 |
| 93-99 | 마지막 문단 | 같음 |
| 101 | 참고/functional-design 끝 | 설명으로 |

## .claude/rules/typescript.md

`paths:` 그대로.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2-5 | 머리 · 제목 | 같음 |
| 7-14 | `contract-type-or-interface` (권함) | 바뀜: 권함이 됐다 |
| 16-18 | `contract-no-explicit-any` | 같음 |
| 19 | `contract-validate-at-edge` | 같음 |
| 20 | `contract-any-reason` | 같음. 「리뷰에서 🟡」는 뺐다. 등급은 리뷰가 정한다 |
| 22-24 | `contract-validate-at-edge` | 같음 |
| 26-29 | `contract-null-in-type` (권함) | 바뀜: 권함이 됐다 |

## .claude/rules/llm-pipeline.md

`paths:` 그대로(깔 때 채운다). LLM을 부르는 코드를 찾는 `code:`를 더했다.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2-6 | 머리 · 제목 | 같음 |
| 8 | 첫 문단 | 같음. 언제 실측했는지는 뺐다(이력) |
| 10 | `llm-no-tools` | 같음 |
| 11 | `llm-untrusted-input` · `llm-scrub-both-ends` | 같음 |
| 12 | `llm-schema-output` · `llm-one-renderer` | 같음 |
| 13 | `llm-code-gate` | 같음 |
| 14 | `llm-measure-noise` (사람) | 같음 |
| 15 | 마지막 줄(`job-paid-one-entry`를 가리킴) · `llm-cost-per-call` (사람) | 같음 |

## .claude/rules/system-docs.md

`paths:` 그대로.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2-7 | 머리 · 첫 문단 | 같음 |
| 9-16 | `sysdoc-when` | 같음 |
| 18-20 | `sysdoc-always-true` | 같음 |
| 21 | `sysdoc-point-not-copy` | 같음 |
| 22 | `sysdoc-why-only` | 같음 |
| 23 | `sysdoc-valid-nots` | 같음 |
| 24 | `sysdoc-no-todo` | 같음 |
| 25 | `sysdoc-seven-parts` | 같음 |
| 26 | `sysdoc-same-pr` | 같음 |
| 28-36 | 「일곱 칸」 | 같음 |
| 38-40 | `sysdoc-seven-parts`의 예외와 끝 줄 | 같음 |

## .claude/rules/testing.md

`paths:` 그대로. 뜻은 PR 3이 바꾼다. 여기서는 id · 이력만 손댔다. 절 번호 0 · 1 · 2는 다른 글이 가리켜 그대로 둔다.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2-7 | 머리 · 제목 | 같음 |
| 9-11 | 0절. 짝 테스트 훅을 이름 대신 하는 일로 적었다 | 같음 |
| 13-22 | 0절의 두 목록. id는 안 붙였다(PR 3에서 새 id로 바뀐다) | 같음 |
| 24-25 | `test-one-place` | 같음 |
| 26 | 0절의 한 문장. id는 PR 3의 `test-behavior-only` | 같음 |
| 28-34 | `test-name-layers`와 표 | 같음 |
| 36 | `test-name-no-prefix` | 같음 |
| 37-38 | `test-name-layers`와 표 | 같음 |
| 40 | 표의 `context` 칸 | 같음 |
| 42-52 | 2절 | 같음 |
| 54 | 없음 | 뺌: 다른 에이전트와 축을 맞춘 사정이라 쓰는 사람이 할 일이 없다 |
| 56-58 | `test-beside-target` | 같음 |
| 59 | `test-extension-split` | 같음 |
| 60 | `test-fix-outside` | 같음 |
| 62-64 | `test-mock-smell` | 같음 |
| 66 | 4절 끝 문장 | 같음 |
| 68-69 | `test-mock-smell` | 같음 |
| 71-79 | 5절 | 같음. 언제 실측했는지는 뺐다(이력) |

## stacks/be/rules/api.md

`paths:`에 `http/*.http`와 `contracts/openapi.json`을 더했다. 나머지는 그대로.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2-9 | 머리 · 제목 | 같음 |
| 11 | `api-thin-controller` · `dep-controller-no-repository`(장치가 잡는 쪽) | 같음 |
| 12 | `contract-no-entity` | 같음 |
| 13 | `job-long-work-202`. 커밋 뒤에 넣는 것은 `job-after-commit`을 가리킴 | 같음 |
| 14 | `contract-status-codes` | 같음 |
| 15 | `fail-one-error-shape` | 같음 |
| 16 | `contract-empty-is-200` | 같음 |
| 17 | `contract-list-truncated` | 같음 |
| 19-21 | `contract-generated-file` | 같음 |
| 22 | `contract-error-codes` | 같음 |
| 23 | `contract-no-any` | 같음 |
| 24 | `contract-named-enum` | 같음 |
| 26-28 | `api-http-request-file` (권함) | 바뀜: 권함이 됐다 |

## stacks/be/rules/db.md

`paths:` 그대로.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2-9 | 머리 · 제목 | 같음 |
| 11 | `db-migration-only` | 같음 |
| 12 | `db-version-timestamp` | 같음 |
| 13 | `db-version-order` (사람) | 같음 |
| 14 | `db-two-step-change` | 같음 |
| 15 | `db-applied-immutable` | 같음 |
| 17-19 | `db-names` | 같음 |
| 20 | `db-same-role-same-name` | 같음 |
| 21 | `db-comment-readable` | 같음 |
| 22 | `db-names` | 같음 |
| 23 | `db-explicit-collation` | 같음 |
| 25-27 | `db-enum-by-name` | 같음 |
| 28 | `db-zoned-time` | 같음 |
| 29 | `db-session-timezone` (사람) | 같음 |
| 30 | `db-aggregate-null-row` | 같음 |
| 31 | `db-no-comma-ids` | 같음 |
| 33-35 | `state-transition-table` | 같음 |
| 36 | `state-unique-twice` | 같음 |
| 37 | `state-unique-twice` | 같음 |
| 38 | `state-conditional-update` | 같음 |
| 40-42 | `db-check-host` (사람) | 같음 |
| 43 | `.claude/rules/secrets.md`의 `secret-env-only` | 같음. 실리는 파일은 더 넓다 |
| 44 | `db-same-engine-test` | 같음. 테스트 파일에서는 `kotlin-test-size`가 같은 말을 싣는다 |

## stacks/be/rules/domain.md

`paths:` 그대로.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2-9 | 머리 · 첫 문단 | 같음 |
| 11-16 | `domain-model-when` | 같음 |
| 18-20 | `calc-decide-inputs` · `calc-decide-result` | 같음 |
| 21 | `dep-domain-pure` | 같음 |
| 22 | `domain-one-mapping` | 같음 |
| 24-26 | `domain-read-direct` | 같음 |
| 28 | `domain-row-per-consumer` | 같음 |
| 30-32 | 「쓰기」의 순서 | 같음 |
| 34 | `domain-record-rejection` | 같음. 예시는 뺐다 |
| 35 | `state-no-write-before-decide`의 끝 문장 | 같음 |
| 37 | `state-no-write-before-decide` | 같음 |
| 39-44 | `fail-value-or-throw` | 같음 |
| 46 | `fail-reject-4xx` | 같음 |
| 48-50 | `domain-decide-no-mock` | 같음 |
| 51 | `domain-no-fp-library` | 같음 |

## stacks/be/rules/service.md

`paths:` 그대로.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2-9 | 머리 · 제목 | 같음 |
| 11 | `job-no-remote-in-tx` | 같음 |
| 12 | `job-record-separately` | 같음 |
| 13 | `job-after-commit` | 같음 |
| 15-17 | `job-step-ledger` | 같음 |
| 18 | `job-idempotent` | 같음 |
| 19 | `job-external-once` | 같음 |
| 21-23 | `fail-no-fake-success` | 같음 |
| 24 | `job-paid-one-entry` | 같음 |
| 26-28 | `log-no-stdout` | 같음 |
| 29 | `log-request-id`. 비밀값은 `.claude/rules/secrets.md`의 `secret-no-log` | 같음 |
| 30 | `log-levels` | 같음 |

## stacks/be/nestjs/rules/nestjs.md

`paths:` 그대로. kit이 없어 예시를 남긴다.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2-7 | 머리 · 첫 문단 | 같음 |
| 9 | 참고/functional-design 「층」의 스택별 표 | 설명으로 |
| 11-21 | 「모양」 | 같음 |
| 23 | `nest-domain-pure`. `@Injectable`은 `calc-no-di-for-pure` | 같음 |
| 24-28 | 「모양」의 린트 조각 | 같음 |
| 30-32 | `nest-switch-decision` | 같음 |
| 34-36 | `domain-no-fp-library` | 같음. 라이브러리 이름 하나(fp-ts)는 뺐다 |

## stacks/be/kotlin-spring/rules/kotlin.md

`paths:` 그대로.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2-9 | 머리 · 제목 | 같음 |
| 11 | `kotlin-dto-nullable` | 같음 |
| 12 | `kotlin-no-bang-bang` | 같음 |
| 13 | `kotlin-dto-nullable` | 같음 |
| 14 | `kotlin-request-nullable` | 같음 |
| 15-17 | `kotlin-constraint-target` · 참고/spring-pitfalls 「검증 어노테이션이 붙는 자리」 | 설명으로 |
| 19-21 | `kotlin-entity-not-data` | 같음 |
| 22 | `kotlin-proxy-plugins` | 같음 |
| 23 | `kotlin-constructor-injection` | 같음 |
| 25-27 | 첫 문단이 `service.md`를 가리킴 | 같음 |
| 28 | `.claude/rules/secrets.md`의 `secret-no-log` | 같음. 모든 `.kt`에 그대로 실린다 |
| 29 | `kotlin-logger` | 같음. 모든 `.kt`에 그대로 실린다 |
| 30 | `kotlin-logger` | 같음 |
| 32-34 | `kotlin-no-word-boundary` | 같음 |
| 36-38 | `kotlin-test-pair` | 같음 |
| 39 | `kotlin-test-size`. 엔진은 `db-same-engine-test`를 가리킴 | 같음 |
| 40 | `kotlin-test-size` · `kotlin-no-prod-profile` | 같음 |

## stacks/be/kotlin-spring/rules/spring-api.md

`paths:` 그대로.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2-9 | 머리 · 첫 문단 | 같음 |
| 11 | 첫 목록 줄(`fail-one-error-shape`의 글자) | 같음 |
| 13-15 | 첫 목록의 계약 파일 줄. 막는 테스트는 `contract-generated-file`의 장치 | 같음 |
| 16 | 첫 목록의 에러 코드 줄 | 같음 |
| 17 | `contract-no-any`(`api.md`) | 같음 |
| 18 | `spring-operation-summary` · `spring-schema-description` | 같음 |
| 19-20 | `spring-schema-required` · 참고/spring-pitfalls 「springdoc이 null 여부를 옮기는 법」 | 설명으로 |
| 21 | 첫 목록의 enum 줄 | 같음 |

## stacks/be/kotlin-spring/rules/spring-data.md

`paths:` 그대로.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2-9 | 머리 · 첫 문단 | 같음 |
| 11 | 표의 `db-migration-only` | 같음 |
| 12 | 표의 `db-version-timestamp` | 같음. 겹쳤을 때의 오류 글은 뺐다 |
| 13 | 표의 `db-enum-by-name` | 같음 |
| 14 | 표의 `db-zoned-time` | 같음 |
| 15 | 표의 `db-session-timezone` | 같음 |
| 16 | 표의 `db-aggregate-null-row` | 같음 |
| 17 | 표의 `secret-env-only` | 같음 |
| 19-21 | `spring-tx-on-service` | 같음 |
| 22 | `spring-no-self-call` · `spring-tx-not-private`(장치가 잡는 쪽) | 같음 |
| 23 | 표의 `job-record-separately`. 이유는 `service.md` | 같음 |
| 24 | 표의 `job-after-commit` | 같음 |

## stacks/be/kotlin-spring/rules/spring-domain.md

`paths:` 그대로.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2-7 | 머리 · 첫 문단 | 같음 |
| 9 | 첫 목록 줄 · `calc-named-callback` | 같음 |
| 11-22 | 첫 목록의 모양 줄. 예시 코드는 이 프로젝트의 실제 판정 함수를 가리킴 | 설명으로 |
| 24 | `dep-domain-pure`(`domain.md`) · `spring-paid-names` | 같음 |
| 25 | 첫 목록의 엔티티 줄 | 같음 |
| 26 | `spring-tx-on-service`(`spring-data.md`) | 같음. `domain/` 파일에는 안 실린다. 거기서는 트랜잭션을 안 쓴다 |
| 27 | `state-no-write-before-decide`(`domain.md`) | 같음 |
| 28 | `spring-clock-bean` | 같음 |
| 29 | `spring-when-decision` | 같음. `else`를 두지 않는다는 말을 더해 컴파일러가 잡게 했다 |
| 30 | `domain-no-fp-library`(`domain.md`) | 같음 |

## stacks/fe/rules/browser-check.md

`paths:` 그대로.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2-7 | 머리 · 첫 문단 | 같음 |
| 9 | `browser-drive-self` (사람) | 같음 |
| 10 | `browser-no-prod` (사람) | 같음 |
| 11-12 | `browser-read-only` (사람) | 같음 |
| 13 | `browser-no-history` (사람) | 같음 |
| 14 | 첫 문단 | 같음 |
| 16-18 | `(사람)` 표시 | 같음 |

## stacks/fe/rules/e2e.md

`paths:` 그대로.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2-9 | 머리 · 첫 문단 | 같음. 스택 표시 대신 줄 안에 Next · 개발 서버라고 적었다 |
| 11-13 | 「구조」의 폴더 줄 | 같음 |
| 14 | `e2e-import-fixtures` · `e2e-pom-shared` | 같음 |
| 15 | `e2e-titles`. 접두 금지는 `testing.md`의 `test-name-no-prefix` | 같음 |
| 16 | `e2e-fixture-provide` | 같음 |
| 17 | `e2e-big-flows` | 같음 |
| 19 | 없음 | 뺌: 이력 |
| 21-23 | `e2e-full-checks` | 같음 |
| 24-25 | `e2e-staging-in-ledger` | 같음 |
| 27-29 | 「피처 테스트」 첫 문장 | 같음 |
| 31-37 | `e2e-route-by-path` | 같음. 예시 코드는 한 줄 글자로 줄였다. 언제 실측했는지는 뺐다(이력) |
| 38 | `e2e-server-fetch-stub` | 같음 |
| 40-43 | `e2e-unknown-501` | 같음 |
| 44 | `e2e-stub-with-screen` | 같음 |
| 46-51 | 「이 레포 현황」 | 같음 |
| 53-55 | `e2e-not-in-verify` | 같음 |
| 56-57 | `e2e-own-port` | 같음 |
| 59-61 | 막는 것마다 장치로 적음: `e2e-import-fixtures` · `e2e-route-by-path` · `e2e-kebab-case` · `test-name-no-prefix` | 같음 |
| 63 | 없음 | 뺌: 장치가 없는 규칙은 표시가 없는 것으로 드러난다 |

## stacks/fe/rules/fsd.md

`paths:` 그대로.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2-5 | 머리 · 제목 | 같음 |
| 7 | 첫 문단 | 뺌: FSD 레포에만 까는 것은 `harness-init`이 정한다 |
| 9-18 | 2절 첫 문장 · 참고/fsd-layout 「레이어」. 쓰기와 읽기의 자리는 `fsd-write-in-features` | 설명으로 |
| 20-23 | 참고/fsd-layout 「`app/`과 라우터」 | 설명으로 |
| 24 | `fsd-thin-route` · 참고/fsd-layout | 같음 |
| 25-26 | 참고/fsd-layout | 설명으로 |
| 27 | `dep-no-test-data` · 참고/fsd-layout 「개발 서버의 가짜 API」 | 같음 |
| 29 | `dep-down-only` | 같음 |
| 31-34 | `dep-no-sibling-slice` | 같음 |
| 35 | `dep-public-api` · `dep-named-exports` · 참고/fsd-layout(스토리 예외) | 같음 |
| 36 | `dep-alias-outside` | 같음 |
| 37 | `react-one-folder` | 같음 |
| 39-41 | 3절 첫 문장 · 참고/fsd-layout | 같음 |
| 43 | `fsd-slice-names` | 같음 |
| 44 | `dep-model-not-ui` · 참고/fsd-layout(세그먼트 사이 방향) | 같음 |
| 45 | 참고/fsd-layout | 설명으로 |
| 46 | `fsd-shared-no-domain` | 같음 |
| 47 | `contract-generated-types` | 같음 |
| 48 | `fsd-env-one-place` · 참고/fsd-layout 「환경 변수」 | 같음 |
| 49 | `.claude/rules/secrets.md`의 `secret-public-env` | 같음 |
| 50 | `.claude/rules/secrets.md`의 `secret-env-files` | 같음 |
| 51 | 참고/fsd-layout 「환경 변수」 | 같음 |
| 52 | 참고/fsd-layout | 설명으로 |
| 53 | `fsd-widget-no-router` | 같음 |
| 54 | 참고/fsd-layout | 설명으로 |
| 56-58 | `fsd-kebab-case` · 참고/fsd-layout(라우트 파일 예외) | 같음. 컴포넌트 PascalCase는 뺐다. JSX가 이미 요구한다 |
| 59 | `fsd-slice-names` | 같음 |
| 60 | `test-beside-target`(`testing.md`) | 같음 |
| 61 | 참고/fsd-layout | 설명으로 |
| 63-65 | 막는 것마다 장치로 적음. 그 목록에만 있던 것: `dep-no-cycle` · `dep-no-test-data` | 같음 |
| 67 | 참고/fsd-layout 「경계 린트를 걸 때」(동적 import) | 설명으로 |
| 69-83 | 참고/fsd-layout 「경계 린트를 걸 때」 | 설명으로 |
| 85-87 | `fsd-page-assembles` · 참고/fsd-layout(화면 컴포넌트 자리) | 같음 |
| 88 | `fsd-one-component` · `fsd-helper-same-file` | 같음. 실측 숫자는 뺐다(이력) |
| 89 | 없음 | 뺌: 다른 파일을 가리키는 줄이다. 두 파일은 `.tsx`에 같이 실린다 |
| 90 | `dep-share-at-third`(`functional-programming.md`) | 바뀜: 「2곳째에서 보고」가 없어졌다. `src/`의 CSS · JSON에는 안 실린다 |

## stacks/fe/rules/hooks.md

`paths:` 그대로.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2-5 | 머리 · 제목 | 같음 |
| 7 | 없음 | 뺌: 「(제안)」이 「(권함)」으로 바뀌어 설명이 필요 없다 |
| 9-11 | `hook-one-concern` (권함) · 참고/react-ui 「훅의 입력과 반환」 | 바뀜: 「제안」이 권함이 됐다 |
| 12 | `hook-effect-in-hook` · `hook-extract-when` | 같음. 「화면 코드가 안 읽힐 때(제안)」는 판정이 안 돼 뺐다 |
| 13 | `hook-extract-when` · `hook-named-by-purpose` · `hook-no-lifecycle` · `hook-one-concern` | 같음 |
| 14 | `hook-named-by-purpose` | 같음 |
| 15 | `state-place-ladder` · 참고/react-ui | 같음 |
| 16 | 참고/react-ui 「훅의 입력과 반환」 | 설명으로 |
| 17 | `hook-one-concern` · `hook-effect-event` | 같음 |
| 18 | `hook-effect-in-hook` · `react-display-props-only` | 같음 |
| 19 | `state-server-in-query` · `state-query-key-factory` · `hook-in-model` | 같음 |
| 20 | `hook-in-model` | 같음 |
| 21 | 「훅」 끝 문장 | 같음 |
| 23-25 | `state-query-key-factory` | 같음 |
| 26 | `state-mutation-place` | 같음 |
| 27-28 | `state-invalidate` | 같음 |
| 29 | `state-optimistic-rollback` | 같음 |
| 31-42 | `state-place-ladder` (권함)와 표 | 바뀜: 「제안」이 권함이 됐다 |
| 44 | 표의 마지막 줄 · `state-store-selector` | 같음 |
| 45 | 참고/react-ui 「범위 스토어」 | 설명으로 |
| 46 | `state-cross-domain` | 같음 |
| 47 | `state-store-selector` · `react-display-props-only` · `test-reset-store` | 같음 |
| 49-52 | `hook-rules-basic` | 같음 |
| 53 | `hook-call-order` | 같음 |
| 55-61 | 참고/react-ui 「훅에서 자주 보는 함정」 | 설명으로 |
| 63-65 | 막는 것마다 장치로 적음 | 같음 |
| 67 | 없음 | 뺌: 장치가 없는 규칙은 표시가 없는 것으로 드러난다 |

## stacks/fe/rules/react-components.md

`paths:` 그대로.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2-7 | 머리 · 첫 문단 | 같음 |
| 9-11 | `calc-render-pure` | 같음 |
| 12 | `react-display-props-only` | 같음 |
| 13 | `calc-no-derived-effect` | 같음 |
| 14 | `calc-rules-in-model`. 단위 테스트는 `testing-fe.md`의 표 | 같음 |
| 15 | `fail-boundary` · `fail-catch-in-handler` | 바뀜: Next 예외가 붙었다 |
| 17 | 참고/functional-design 「층」의 스택별 표 | 설명으로 |
| 18 | `react-named-handler` | 같음 |
| 19 | `react-no-habit-memo` (권함) | 바뀜: 권함이 됐다 |
| 20 | `state-copy-update` | 같음 |
| 21 | `dep-share-at-third` · 참고/react-ui 「컴포넌트 폴더」 | 바뀜: 「2~3곳」이 「세 곳째」가 됐다. Next의 루트 `app/*.tsx`에는 이 줄이 안 실린다. 그 파일은 조립만 해서 공용으로 올릴 것이 없다 |
| 22 | `react-300-lines` · 참고/react-ui | 같음 |
| 23 | `react-arrow` | 같음 |
| 24 | `react-callbacks-last` | 같음 |
| 26-38 | `react-one-folder` · 참고/react-ui 「컴포넌트 폴더」 | 설명으로 |
| 40-42 | 참고/react-ui 「컴포넌트 폴더」 | 설명으로 |
| 44-46 | 「스타일 (tailwind)」 첫 줄 | 같음 |
| 48 | `style-no-apply` · 참고/react-ui 「스타일」 | 같음 |
| 49 | `style-tokens` | 같음 |
| 50 | `style-cn` · 참고/react-ui 「스타일」 | 같음 |
| 51 | `style-variants` | 같음 |
| 52 | `style-no-apply` | 같음 |
| 53 | `style-no-outer-margin` | 같음 |
| 54 | 참고/react-ui 「스타일」 | 설명으로 |
| 56-58 | `fail-boundary` · `fail-boundary-places` | 바뀜: Next 예외가 붙었다 |
| 59-60 | `fail-boundary` · 참고/react-ui 「경계」 | 설명으로 |
| 61 | `fail-auth-upward` | 같음 |
| 63-67 | `form-schema-in-model` | 같음. 리졸버 이름은 뺐다 |
| 68 | `form-server-error` | 같음 |
| 70-72 | 막는 것마다 장치로 적음. 그 목록에만 있던 것: `react-a11y` | 같음. 표시 부품에서 `swr`을 막는 것은 뺐다. 이 팩은 TanStack Query를 쓴다 |
| 74 | 없음 | 뺌: 장치가 없는 규칙은 표시가 없는 것으로 드러난다 |

## stacks/fe/rules/testing-fe.md

`paths:` 그대로. 뜻은 PR 3이 바꾼다.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2-7 | 머리 · 첫 문단 | 같음 |
| 9-15 | `test-one-tool-per-place`의 표. `features`와 `widgets`를 한 줄로 합침 | 같음 |
| 17 | 표 아래 문단 | 같음. 알려진 한계 한 문장은 뺐다 |
| 18 | `next-no-async-render-test`(`nextjs.md`)를 가리킴 | 같음 |
| 19 | 없음 | 뺌: `testing.md`가 같은 파일에 실린다 |
| 21-23 | `test-render-helper` | 같음 |
| 24 | `test-fresh-client` · 참고/testing-fe-setup 「렌더 헬퍼」 | 같음 |
| 25-26 | 참고/testing-fe-setup 「렌더 헬퍼」 | 설명으로 |
| 27 | `test-reset-store` · 참고/testing-fe-setup | 같음 |
| 28 | `test-query-by-role` | 같음 |
| 30-32 | `msw-one-handler-place` | 같음 |
| 33 | `msw-function-per-case` | 같음 |
| 34-35 | 참고/testing-fe-setup 「MSW」 | 설명으로 |
| 36 | `msw-no-global-default` · 참고/testing-fe-setup | 같음 |
| 37 | 참고/testing-fe-setup 「렌더 헬퍼」 | 설명으로 |
| 38-39 | 참고/testing-fe-setup 「MSW」 | 설명으로 |
| 41-51 | 참고/testing-fe-setup 「엣지 5축을 사용자 장면으로」 | 설명으로 |
| 53-55 | 참고/testing-fe-setup 「스토리의 play」 | 설명으로 |
| 56 | `story-fixed-data` | 같음 |
| 58-60 | 표의 `pages` 줄 | 같음 |
| 62-73 | 「이 레포 현황」 | 같음 |
| 75-77 | `test-extension-split`(`testing.md`) · 참고/testing-fe-setup 「확장자」 | 같음 |
| 79-81 | `test-name-no-prefix` · `test-beside-target`의 장치 | 같음 |
| 83 | 없음 | 뺌: 장치가 없는 규칙은 표시가 없는 것으로 드러난다 |

## stacks/fe/nextjs/rules/nextjs.md

`paths:` 그대로.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2-7 | 머리 · 제목 | 같음 |
| 9 | `next-client-at-leaf` | 같음 |
| 10 | `.claude/rules/secrets.md`의 `secret-public-env` | 같음 |
| 11 | `next-server-only` | 같음 |
| 12 | `next-env-at-start` | 같음 |
| 14-16 | `next-generated-types` | 같음. 생성 도구 이름은 뺐다 |
| 17 | `next-parse-external` | 같음 |
| 18 | `next-one-owner` | 같음 |
| 19-20 | `next-read-on-server` | 같음 |
| 21 | `next-no-prefetch-hydration` | 같음 |
| 22 | `next-one-owner` | 같음 |
| 23 | `next-check-docs` | 같음 |
| 25-27 | `next-thin-route` | 같음 |
| 28 | `next-loading-error` | 같음 |
| 30-41 | 참고/next-versions | 설명으로 |
| 43-45 | 「FSD를 쓸 때」 첫 문장 | 같음 |
| 47-48 | `next-fsd-layers` | 같음 |
| 49 | `next-route-reexport` | 같음 |
| 50 | `next-index-server` | 같음 |
| 51 | `next-cache-beside-read` | 같음 |
| 52 | 참고/next-versions의 `proxy.ts` 줄 | 설명으로 |
| 53 | `next-action-in-features` (권함) | 바뀜: 「제안」이 권함이 됐다 |
| 54 | `next-global-place` (권함) | 바뀜: 「제안」이 권함이 됐다 |
| 56-58 | `next-no-async-render-test` | 같음 |
| 60-62 | 막는 것은 `fsd.md`의 장치로 적음. 루트 `app/`만의 것: `next-root-public-api` · `next-root-env` | 같음 |

## stacks/fe/react-vite/rules/bundle.md

`paths:` 그대로.

| 옛 줄 | 새 자리 | 뜻 |
|---|---|---|
| 2-5 | 머리 · 제목 | 같음 |
| 7 | `bundle-lazy-heavy` | 같음. 실측 숫자는 뺐다(이력) |
| 8 | `bundle-check-chunks` (사람) | 같음 |
| 9 | `bundle-keep-limit` | 같음 |
| 10 | 끝 문장 | 같음 |
