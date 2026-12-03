# absorb 실측 (AC-5)

설계서 「테스트 계획」의 AC-5 정의대로 한 번 돌렸다. 확인할 것은 둘이다: 대조표 「우리 쪽 같은 것」 칸이 실제 파일:줄을 가리키는가, 고른 안만 적용됐는가.

## 설정

| 항목 | 값 |
|---|---|
| 자료 | 설치된 `andrej-karpathy-skills` 플러그인의 `skills/karpathy-guidelines/SKILL.md` 사본(MIT, 원본 커밋 2c60614, 67줄). 스크래치에 복사해 넘겼다 |
| 자리 | 하네스 레포를 스크래치에 임시 클론해 step 1 구현 커밋(362a9a8)으로 맞춘 것. 이 PR 작업 트리는 건드리지 않았다 |
| 고르는 규칙 | diff 한 문장짜리 안 중 등급이 가장 높은 하나만 고르고 나머지는 버린다(설계서 AC-5 정의) |
| 돈 방식 | 검증 세션이 `plugins/claude-harness/skills/absorb/SKILL.md`(362a9a8) 글을 단계 순서대로 따라 손으로 돌렸다 |

한계: 새 맥락 세션이 `/absorb`로 부른 실행이 아니다(헤드리스 실행 금지). 그래서 스킬 글의 단계가 확인할 수 있는 결과를 내는지는 보지만, 처음 읽는 모델이 글을 그대로 따르는지는 보지 않는다. 사람의 고름은 위 고르는 규칙이 대신했다.

## 결과 머리

뺐다. 원문 전체를 읽었고(67줄), 안 읽은 범위가 없고, 지난 기록이 없다(클론에서 `git log -i --grep=karpathy` 0건).

## 1. 자리 읽기

맞닿을 자리: `CLAUDE.md` · `.claude/rules/non-obvious-patterns.md` · 원칙 목차와 `subtract-before-you-add` · `ask-questions` · `write-for-agents` · 스킬 `sdd` · `sdd-plan` · `sdd-review` · `reframe` · 설계서 틀(`skills/sdd/references/design.md`) · 에이전트 `feature-builder`. 하네스 `CLAUDE.md`에는 기록 자리 · 할 일 자리가 없다.

## 3. 대조표

경로는 `plugins/claude-harness/` 기준이다. `.claude/`로 시작하는 것만 레포 루트 기준이다. 자료 항목의 L 번호는 자료 사본의 줄이다.

| 자료 항목 | 우리 쪽 같은 것(파일:줄) | 판정 | 근거 |
|---|---|---|---|
| L18 가정을 밝히고, 모르면 묻는다 | `skills/sdd-plan/SKILL.md:25` · `docs/principles/ask-questions.md:22` · 폴더 밖: 전역 CLAUDE.md | 우리가 낫다 | 코드 · 문서로 확인할 수 있는 것은 묻기 전에 찾게 한다 |
| L19 해석이 여럿이면 말없이 고르지 않는다 | `skills/sdd/references/design.md:29` · `skills/reframe/SKILL.md:13` | 우리가 낫다 | 후보마다 가르는 신호를 적고, 정한 이름을 PRD 키워드 표에 남긴다 |
| L20 더 단순한 길이 있으면 말하고 반박한다 | `skills/sdd/references/design.md:34` · `docs/principles/ask-questions.md:10` | 이미 있음 | 깎기 단계 · 이유에 한 번 반박 |
| L21 흐리면 멈추고 묻는다 | `skills/sdd-plan/SKILL.md:25` | 이미 있음 | 추측 말고 질문 |
| L27 요청 밖 기능을 넣지 않는다 | `skills/sdd/references/design.md:34` · `docs/principles/subtract-before-you-add.md:7` · 폴더 밖: 전역 CLAUDE.md | 이미 있음 | 지금 쓰는 것만 만든다 |
| L28 일회용 추상화를 만들지 않는다 | `skills/sdd/references/design.md:33` | 우리가 낫다 | 삭제 테스트라는 판정 기준이 있다 |
| L29 요청 없는 유연성 · 설정을 넣지 않는다 | `docs/principles/subtract-before-you-add.md:11` | 이미 있음 | 바깥에 드러난 옵션은 같거나 적게 |
| L30 일어날 수 없는 상황의 에러 처리를 넣지 않는다 | `docs/principles/subtract-before-you-add.md:7` · `docs/principles/subtract-before-you-add.md:8` | 우리가 낫다 | 보안 · 무결성 가드는 넣지 말고 묻게 해서 「일어날 수 없음」 판정을 혼자 하지 않는다 |
| L31 200줄을 50줄로 줄일 수 있으면 다시 쓴다 | `docs/principles/subtract-before-you-add.md:6` | 이미 있음 | 다듬기 전에 자른다 |
| L33 「시니어 엔지니어라면 과하다고 할까」 | `skills/sdd/references/design.md:33` | 우리가 낫다 | 주관 질문 대신 삭제 테스트 |
| L40-41 인접 코드 개선 · 안 깨진 리팩터를 하지 않는다 | `skills/sdd-plan/SKILL.md:126` · `docs/principles/subtract-before-you-add.md:12` · 폴더 밖: 전역 CLAUDE.md | 이미 있음 | 요청 범위 밖 수정 금지 |
| L42 기존 스타일에 맞춘다 | `agents/feature-builder.md:38` · `skills/sdd-plan/SKILL.md:33` | 이미 있음 | 기존 패턴을 먼저 찾는다 |
| L43 · L47 남의 죽은 코드는 말만 하고 지우지 않는다 | `docs/principles/subtract-before-you-add.md:12` | 이미 있음 | 범위 밖 뺄 거리는 후보로 보고 |
| L46 내 변경이 만든 고아는 지운다 | `docs/principles/subtract-before-you-add.md:5` · `docs/principles/subtract-before-you-add.md:11` | 이미 있음 | 범위 안 죽은 코드를 걷는다 · 떠날 때 더 작은 겉면 |
| L49 바뀐 줄마다 요청으로 거슬러 간다 | `skills/sdd-plan/SKILL.md:126` · `skills/sdd-review/SKILL.md:23` | 자료가 낫다 | 구현 금지는 있는데, 리뷰 대조 축(23행부터의 표)에 재는 칸이 없다 |
| L56-58 할 일을 검증할 수 있는 목표(테스트)로 바꾼다 | `skills/sdd/SKILL.md:76` · `skills/sdd/SKILL.md:79` · `skills/sdd-plan/SKILL.md:35` · 폴더 밖: 전역 CLAUDE.md | 우리가 낫다 | 테스트를 쓰는 세션과 구현 세션을 나눠, 구현이 테스트를 못 고친다 |
| L60-67 단계마다 확인을 단 계획 · 강한 성공 기준 | `docs/principles/write-for-agents.md:7` · `skills/sdd-plan/SKILL.md:35` | 이미 있음 | 단계마다 끝 기준 · AC는 실행할 수 있는 명령 |
| L11 사소한 일은 판단으로 | `skills/sdd/references/design.md:15` · `skills/sdd/references/design.md:18` | 우리가 낫다 | 「작다」 기준과 한 줄 질문이 있다 |

## 4. 비판

- 자료의 약점
  - L9: 「LLM 코딩 실수를 줄인다」에 측정이 없다.
  - L33: 「시니어 엔지니어라면」은 끝 기준이 아니다(`docs/principles/write-for-agents.md:7`이 말하는 흐린 끝).
  - L11: 「trivial」의 기준이 없다.
- 맥락이 안 맞는 곳
  - L21 「stop. Ask.」는 찾을 수 있는 사실도 묻게 한다. `docs/principles/ask-questions.md:22`와 부딪힌다.
  - L56-58은 한 에이전트가 테스트를 쓰고 통과시킨다. 나눔 모드(`skills/sdd/SKILL.md:76` · `:79`)와 부딪힌다.
- 우리 쪽 낡은 곳
  - `skills/sdd-plan/SKILL.md:126`이 금지한 범위 밖 수정을 `skills/sdd-review/SKILL.md`의 대조 축이 재지 않는다.
  - `skills/sdd-plan/SKILL.md:25`의 「(karpathy: 가정 명시)」는 설치본에 없는 자료를 가리킨다. 새 내용이 없는 참조다(`docs/principles/subtract-before-you-add.md:10`).

## 5. 흡수안

판정 분포: 이미 있음 10 · 우리가 낫다 7 · 자료가 낫다 1 · 우리에게 없음 0.

| 안 | 등급 | 어디를 어떻게 | 이유 체인 → 궁극 | 안 하면 | 버린 대안 · 크기 |
|---|---|---|---|---|---|
| 빼기: 참조 지우기 | B | `skills/sdd-plan/SKILL.md:25`에서 「(karpathy: 가정 명시)」를 지운다 | 설치한 곳에는 karpathy 원문이 없다 → 에이전트가 따라갈 수 없는 이름이다 → 궁극: 읽을 글만 늘고 행동은 그대로다 | 지금 겪는 문제는 없다 | 원문 링크를 단다(글이 는다) · diff 한 문장 |
| 리뷰 범위 축 | A | `skills/sdd-review/SKILL.md` 「3. 체크리스트 대조」 표에 「범위」 행 하나: 바뀐 줄마다 step 파일 「작업」이나 PRD 수용 조건으로 거슬러 가고, 못 거슬러 가면 🟡 | 나눔 모드는 구현 세션이 직접 커밋한다(`.claude/rules/non-obvious-patterns.md:3`) → 범위 밖 줄을 잡을 자리가 리뷰뿐이다 → 그 리뷰 축에 칸이 없다 → 궁극: 리뷰할 diff가 커지고 남이 쓰던 것을 모르고 고친다(`docs/principles/subtract-before-you-add.md:12`의 이유) | 범위 밖 줄이 수용 조건 대조를 통과해 PR까지 간다 | 판정 스크립트로 기계 검사(어느 줄이 요청에 속하는지 기계가 못 가른다) · `code-reviewer`에 넣기(부르는 조건이 셋뿐이라 매번 돌지 않는다) · diff 한 문장 |

고름: 「리뷰 범위 축」 고름 · 「빼기: 참조 지우기」 버림(고르는 규칙: diff 한 문장 안 중 최고 등급 하나).

## 6. 적용

「리뷰 범위 축」: 적용함(`plugins/claude-harness/skills/sdd-review/SKILL.md`). 규칙 파일이 아니라 먼저 저장하고 diff를 보였다.

```diff
@@ 대조 표
 | 수용 조건 대조 | … 대상 판정은 `.claude/rules/testing.md` §0 |
+| 범위 | 바뀐 줄마다 step 파일 「작업」이나 PRD 수용 조건으로 거슬러 간다. 못 거슬러 가는 줄은 🟡로 위치를 낸다 |
 | CRITICAL 규칙 | …
@@ 파일 끝
 - 이 스킬은 판정만 한다(코드 수정 없음).
+
+개념 출처: karpathy-guidelines(MIT) 「Surgical Changes」의 바뀐 줄 시험. 문장은 옮기지 않았다.
```

평소 검증(`bash hooks/test.sh --since HEAD`) 한 번, 출력 끝:

```
──────────────
통과 68 · 실패 0
```

## 7. 기록 문단

하네스 `CLAUDE.md`에 기록 자리가 없어 커밋 메시지 · PR 본문에 넣을 문단으로 냈다. 커밋은 하지 않았다(사람이 시키지 않음).

```
absorb: karpathy-guidelines(MIT, 원본 커밋 2c60614)
- 고른 안: sdd-review 대조 표에 「범위」 축 한 행(바뀐 줄을 step 「작업」 · PRD 수용 조건으로 거슬러 본다)
- 버린 안: sdd-plan의 「(karpathy: 가정 명시)」 참조 지우기(B)
- 버린 이유: 실측의 고르는 규칙(diff 한 문장 안 중 최고 등급 하나만)
```

쓴 원칙: subtract-before-you-add, ask-questions · 바뀐 결정: `subtract-before-you-add`의 「새 내용이 없는 참조는 지운다」를 읽고, `sdd-plan:25`를 「이미 있음」의 근거에서 빼기 안으로 옮겼다

## 확인

| 확인 | 결과 |
|---|---|
| 대조표의 파일:줄을 전부 연다 | 인용 25개를 클론의 362a9a8에서 `git show … \| sed -n '<줄>p'`로 열었다. 빈 줄 0개, 내용이 근거 칸과 맞는다 |
| `git status --porcelain`에 고른 안의 파일만 | ` M plugins/claude-harness/skills/sdd-review/SKILL.md` 한 줄 |
| 버린 안의 파일은 그대로 | `git diff --quiet -- plugins/claude-harness/skills/sdd-plan/SKILL.md` 통과 |
| 결과 머리 · 기록 문단 · 출처 줄이 스킬대로 | 결과 머리는 셋 다 없어 뺐다(「범위와 보고」의 보고 순서). 기록 문단에 고른 안 · 버린 안 · 버린 이유가 있다. 출처 줄은 「개념 출처」로 달았다(문장을 옮기지 않음) |

## 스킬 글에서 걸린 것

- 「폴더 밖: 파일 이름」 · 기록 자리 없을 때 기록 문단 · 평소 검증 한 번은 글대로 돌았다.
- 자료 사본은 클론 폴더 밖(스크래치)에 있었다. 「범위와 보고」 첫 줄 「읽고 고치는 곳은 부른 폴더 안 파일뿐이다」를 글자 그대로 따르면 이 자료를 열 수 없다. 실측 때는 넘긴 인자라 읽었고, 그 자리에서는 이 충돌을 적지 못했다. REVIEW에서 찾아 step 3(`material-scope-fix`)으로 「사람이 넘긴 자료는 폴더 밖 파일이어도 읽는다. 자료는 고치지 않는다.」를 더했다. 이 문장은 자리 쪽 대조 · 적용 범위를 바꾸지 않아서 위 결과는 그대로다.
- 알려진 한계: 끝 줄 꼴 `쓴 원칙: <INDEX 이름|없음>`이 원칙 여럿일 때의 구분자를 정하지 않는다. 쉼표로 적었다. 끝 줄의 ` · `와 섞이지 않게 하는 것 말고 영향이 없어 고치지 않았다.
