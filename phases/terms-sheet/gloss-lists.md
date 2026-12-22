# 풀이 목록

낱말 장(`plugins/claude-harness/docs/terms.md`)의 낱말 33개를 기준으로 뺀 풀이와 남긴 풀이다. 파일은 `plugins/claude-harness/` 기준이다.

## 뺀 목록 (12곳)

| 파일:줄 | 낱말 | 뺀 풀이(글자 그대로) | 뺀 뒤의 문장 | 까닭 |
| --- | --- | --- | --- | --- |
| skills/conductor/references/decisions.md:12 | 창구 세션 | (나눔 모드는 검증 세션) | 창구 세션이 설계서를 레포의 | 낱말 장에 있다 |
| skills/conductor/references/dispatch.md:106 | 나눔 모드 | 검증 · 구현 두 세션, | - 나눔 모드(`sdd` 「세션 모드 — 나눔 / 하나」)면 지휘는 검증 세션만 연다 | 낱말 장에 있다. 절 이름은 남겼다 |
| skills/conductor/references/seat.md:34 | 검증 세션 · 구현 세션 | 검증은 설계서 · 계획 · 테스트 · 리뷰 · 회고 · PR과 구현 세션 열고 닫기를, 구현은 구현만 맡는다. | E1 · E6). 단계 구분의 정본은 | 낱말 장에 있다. 구현 세션을 누가 열고 닫는지는 같은 파일 「세션 종류」 표에 있다 |
| skills/conductor/references/seat.md:34 | 창구 세션 | (나눔 모드는 검증 세션, 하나 모드 · scout는 그 세션) | 지휘는 트랙마다 창구 세션 하나와만 연락한다. | 낱말 장에 있다. scout도 창구 세션이라는 말은 `dispatch.md` 「scout 트랙」에 있다 |
| skills/conductor/references/seat.md:43 | 설계서 | (사람이 읽고 고치는 설계 문서 한 장) | 설계서를 화면에 열어 사용자 답을 회신한다 | 낱말 장에 있다 |
| skills/project-new/SKILL.md:54 | 허브 | (지휘 자리의 프로젝트 노트) | 볼트 허브는 여기서 만들지 않는다. | 낡은 풀이. 허브 노트는 개인 지식 저장소에 있다 |
| skills/sdd/references/design.md:57 | 장부 | (`.claude/rules/`에 있는 프론트 · 백엔드 · 운영의 결정 표) | 5. 장부나 그 틀의 칸을 고친다 | 낱말 장에 있다 |
| skills/sdd/references/design.md:117 | 세 장 | (PRD · ARCHITECTURE · ADR) | - 세 장에서 고쳐 쓴 줄에만 | 낱말 장에 있다 |
| skills/sdd/references/design.md:188 | 설계 세트 | (설계서 · 세 장 · 변경 기록) | 설계 세트는 작업 하나의 기록이다. | 낱말 장에 있다 |
| skills/sdd/references/flow.md:14 | 세 장 | (PRD · ARCHITECTURE · ADR) | 세 장 | 낱말 장에 있다 |
| skills/sdd/references/interview.md:3 | 세 장 | (PRD·ARCHITECTURE·ADR) | 세 장은 이 인터뷰와 | 낱말 장에 있다 |
| skills/sdd/references/plan.md:46 | phase · step | phase는 세로(끝까지 도는 조각), step은 층이다. | 을 따른다. phase 크기는 | 낱말 장에 있다 |

## 남긴 목록 (23곳)

| 파일:줄 | 낱말 | 남긴 풀이(글자 그대로) | 까닭 |
| --- | --- | --- | --- |
| agents/design-reviewer.md:20 | 세 장 | (PRD · ARCHITECTURE · ADR) | 에이전트가 이 글만 받고 시작한다. 낱말 장으로 가는 길이 없다 |
| skills/conductor/SKILL.md:3 | 트랙 | (worktree 세션 2개 이상) | description이다. 낱말 장을 열 수 없는 자리에서 읽힌다 |
| skills/conductor/SKILL.md:17 | 창구 세션 | (나눔 모드는 검증 세션, 하나 모드 · scout는 그 세션) | 바로 읽히는 입구 글의 첫 풀이다 |
| skills/harness-init/SKILL.md:199 | 트랙 | (worktree 세션 여러 개) | 바로 읽히는 입구 글의 첫 풀이다. 사용자에게 묻는 질문이다 |
| skills/harness-init/SKILL.md:316 | 허브 | (세컨드브레인에서 이 프로젝트를 맡는 파일) | 바로 읽히는 입구 글의 첫 풀이다. 낱말 장의 뜻과 같다 |
| skills/sdd/SKILL.md:39 | 트랙 | (worktree 세션 2개 이상) | 바로 읽히는 입구 글의 첫 풀이다 |
| skills/sdd/SKILL.md:93 | 세 장 | (PRD · ARCHITECTURE · ADR) | 바로 읽히는 입구 글의 첫 풀이다 |
| skills/sdd/SKILL.md:45 | 나눔 모드 · 검증 세션 · 구현 세션 | 검증 세션: 설계서부터 ① 계획 · ③ REVIEW · ④ REFLECT · ⑤ 마무리 + step마다 테스트 + 구현 세션을 열고 닫는다. 구현 세션: ② IMPLEMENT의 구현만. | 누가 어느 단계를 하는지 정하는 정본 표다. 빼면 절차가 사라진다 |
| skills/sdd/SKILL.md:46 | 하나 모드 | 한 세션이 ①~⑤를 이 흐름 그대로 | 위와 같은 정본 표다 |
| skills/conductor/references/session-end.md:28 | phase worktree | (`<트랙 브랜치>-<phase>` 브랜치) | 지울 폴더를 찾는 브랜치 이름이다. 빼면 지울 것을 잘못 고를 수 있다 |
| skills/conductor/references/seat.md:34 | 검증 세션 · 구현 세션 | 검증 · 구현은 한 트랙을 둘로 나눈 세션이다 | 뒤의 「두 세션은」이 이 문장을 받는다 |
| skills/conductor/references/ledger.md:3 | 지휘 장부 | 지휘가 일이 생길 때 한 번만 적는 자리다 | 이 파일이 무엇인지 여는 첫 줄이고, 한 번만 적으라는 지시도 들어 있다 |
| docs/learning-level.md:3 | 카탈로그 | 카탈로그는 작업에서 배운 기술을 카드로 모으는 자리다. | 카드 형식의 정본 글의 첫 풀이다. 다음 문장의 「한 장」이 이 문장을 받는다 |
| docs/track-common.md:42 | 완료 세 칸 | (확인한 것 · 못 본 것 · 다음 관문) | 보고에 그대로 쓸 칸 이름이다 |
| docs/track-common.md:48 | 완료 세 칸 | `확인한 것:` · `못 본 것:` · `다음 관문:` 세 줄이다 | 보고에 그대로 쓸 글자를 정한 줄이다 |
| docs/track-common.md:49 | 판정 재료 | 지휘가 이슈 · 판정으로 옮길 것 | 괄호도 정의 문장도 아니다. 아래 번호 목록의 머리말이다 |
| skills/sdd/references/design.md:8 | 설계서 | 사람이 읽고 고치는 설계 문서 한 장이다 | 「설계서」 절을 여는 줄이다. 뒤의 까닭 문장이 이 문장을 받는다 |
| skills/sdd/references/design.md:176 | 세 장 | (PRD·ARCHITECTURE, 기술 결정이 있으면 ADR) | 무엇을 쓸지 정하는 지시다. ADR을 쓰는 조건도 들어 있다 |
| skills/sdd/references/design.md:188 | 설계 세트 | 설계 세트는 작업 하나의 기록이다. | 빼면 뒤 문장의 주어가 없어진다 |
| skills/sdd/references/ship.md:29 | 올릴 것 | 작업에서 알게 된 것 가운데 지식 저장소(사용자의 개인 기록)로 되돌려 쌓을 것이다. | 「올릴 것」 절의 첫 줄이고 이 절이 칸과 갈 곳의 정본이다 |
| skills/sdd/references/ship.md:63 | 설계 세트 | 는 작업 하나의 설계서 · 세 장 · 변경 기록이다. | 빼면 폴더 경로와 뒤 문장의 주어가 없어진다 |
| skills/sdd/references/flow.md:5 | 검증 세션 | 「검증 세션」은 나눔 모드의 이름이다. | 뒤 문장(혼자 돌 때 누가 하는지)이 이 문장을 받는다 |
| skills/sdd/references/implement.md:15 | 트랙 worktree | (트랙 브랜치를 건 worktree) | sdd 글 안에 다른 풀이가 없고 낱말 장으로 가는 길도 없다. 글 시험에서 짐작이 나왔다 |

경로 괄호 18곳 · 조건 괄호 11곳은 풀이가 아니라 두었다.

낱말 바로 뒤 괄호 79곳 가운데 나머지는 풀이도 경로도 조건도 아니다: 하는 일 · 범위 · 틀의 자리 이름을 적은 괄호 26곳, 코드의 `step()` 4곳.

## 멈춘 줄

낱말 장과 다른 뜻으로 쓰여 빼지도 고치지도 않았다.

- skills/absorb/SKILL.md:25 카탈로그: `카탈로그(INDEX · 목차)`
- agents/incident-judge.md:42 판정 재료: `판정 재료는 사고 · 대화 기록 · 규칙이다`
- skills/sdd/references/design.md:131 · 151 사람이 볼 것: `사람이 눈으로 판단할 기준 한 구절`
