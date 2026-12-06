# ARCHITECTURE — 튜토리얼 스킬 (tut)

## 개요

- 새 스킬 폴더 하나(`plugins/claude-harness/skills/tutorial/`)를 더한다. 훅 · 스크립트 · 다른 스킬 본문은 그대로다. 바뀌는 기존 파일은 `skills/explain/references/area-map.md`의 「쓰는 곳」 줄과 README 스킬 표 한 줄이다. 레포 구조는 루트 `CLAUDE.md` 「구조」 절 (← 3. 전체 구조)

## 계층 배치

```mermaid
flowchart TB
  S[tutorial/SKILL.md 🆕<br/>대상 잡기 · 읽기 순서 · 장 나누기 · 렌즈 · 저장]
  A[tutorial/references/arch-map.md 🆕<br/>띠 넷 · 연결 표시 · 증거]
  T[tutorial/assets/tutorial-template.html 🆕<br/>배치 · 채움 자리 · 사본 없음]
  V[(explain/references/learn-look.md<br/>학습용 틀 트랙 정본 · 구현은 learn-template.html)]
  M[explain/references/area-map.md ✏️<br/>쓰는 곳 줄만]
  L[explain/scripts/learn_path.py<br/>저장 경로 · 그대로]
  H[how · why SKILL.md<br/>읽는 절차 · 그대로]
  S --> A
  S --> T
  T -.따른다.-> V
  S --> M
  S --> L
  S --> H
```

- `SKILL.md`: 언제 무엇을 읽고 어떤 장을 어떻게 채우나. 영역 지도 규칙 · How 장 읽는 절차 · 근거 찾는 절차는 다시 쓰지 않고 가리킨다 (← 10. 상세 설계)
- `references/arch-map.md`: 아키텍처 지도 규칙 한 곳. What 장만 쓴다 (← 4. 고른 안과 버린 안)
- `assets/tutorial-template.html`: 화면 배치와 채움 자리. 색 · 글꼴 · 그림 카드 · 넘기기는 `learn-look.md`를 따르고, 그 구현(학습용 틀 `<style>` 첫 블록 · `<script>`)은 사본을 두지 않고 만들 때 읽어 넣는다 (← 4. 고른 안과 버린 안)

## 데이터 흐름

```mermaid
flowchart LR
  IN[레포 폴더 · 렌즈 · 범위] --> RD[읽기<br/>git log · README · 스키마 · 호출 줄]
  RD --> CH[장 3~5개로 나눈다<br/>Why → What → How]
  CH --> FL[틀 복사 · 채움<br/>렌즈 칸만 다르다]
  FL --> P[learn_path.py new]
  P --> OUT[(사용자 자리 HTML 한 장)]
```

- 대상 레포는 읽기만 한다. git은 읽는 명령(`log` · `show` · `ls-files` · `tag`)만 쓴다 (← 8. 상황별 동작)

## 경계 · 의존 방향

- `tutorial`은 explain의 파일 넷만 가리킨다: `references/area-map.md` · `references/learn-look.md` · `scripts/learn_path.py` · 학습용 틀의 `<style>` 첫 블록과 `<script>`(읽어 넣기만). explain `SKILL.md` 본문과 학습용 틀의 층 · 칸에는 기대지 않는다 (← 4. 고른 안과 버린 안)
- `tutorial`은 `how` 「어떻게 도나」 · 「안 읽은 곳」과 `why` 검증 모드 코드 결정 줄을 읽는 절차로 가리킨다. 그 스킬들은 `tutorial`을 모른다 (← 3. 전체 구조)
- 플러그인 글은 개발 쪽 파일을 불러오지 않는다(루트 `CLAUDE.md` 의존 방향) (← 검증 세션)

## 상태 관리 규약

- 상태가 없다. 영역 지도 체크는 저장하지 않는다(`area-map.md` 규칙) (← 6. 목표와 비목표)

## 불변 규칙

- 대상 레포에 파일을 쓰지 않는다. 쓰는 파일은 저장 스크립트가 낸 경로의 HTML 하나다 (← 우리 칸)
- 결과 HTML은 자기완결이다(외부 요청 0개) (← 우리 칸)
- 읽은 코드의 토큰 · 키 · `.env` 값은 HTML에 옮기지 않는다. 이름과 위치만 쓴다 (← 8. 상황별 동작)
- 포트폴리오용 대안 · 검증 칸은 기록이 없으면 「기록 없음」과 질문 한 줄이다. 지어내지 않는다 (← 8. 상황별 동작)
- explain 학습용 틀 · explain `SKILL.md`는 고치지 않는다 (← 우리 칸)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/skills/tutorial/SKILL.md` | 새로 쓴다: 설명 첫 줄 · 대상 잡기 · 읽기 순서 · 장 나누기 · 장 꼴 · 렌즈 · 저장 · 범위 · 보고 · 재시도 · 기본값 | 10. 상세 설계 |
| `plugins/claude-harness/skills/tutorial/references/arch-map.md` | 새로 쓴다: 띠 넷 · 노드 · 연결 표시 · 증거와 주장 · 끊기면 보이는 연결 · 기본값 | 10. 상세 설계 |
| `plugins/claude-harness/skills/tutorial/assets/tutorial-template.html` | 새로 쓴다: 표지 · 전체 지도 · 장마다 화면(들어가기 · 사례 · 안쪽 동작 · 결정 카드 · 장 끝) · 아키텍처 지도 · 요청 추적(그림 자라기) · 안 읽은 곳 · 출처. 학습용 틀 스타일 · 스크립트는 채움 자리만 | 10. 상세 설계 |
| `plugins/claude-harness/skills/explain/references/area-map.md` | 「쓰는 곳」 줄에 튜토리얼(답하는 자리 = 장)을 더한다 | 10. 상세 설계 |
| `README.md` | 스킬 표에 `tutorial` 한 줄 | 6. 목표와 비목표 |

## 요청 하나 따라가기

- `/tutorial . 포트폴리오용` → git 최상위를 대상으로 잡는다 → README · 문서 · `git log`로 Why를 읽는다 → 스키마 · 인터페이스 · 호출 줄로 아키텍처 지도를 그린다(`arch-map.md`) → `how` 「어떻게 도나」대로 핵심 요청 하나를 따라간다 → 장 3~5개로 나누고 영역 지도를 쓴다(`area-map.md`) → 틀을 복사해 채운다(12살 단락 없음, 장마다 결정 카드, 맨 위 가리기 안내) → `learn_path.py new tutorial-<레포>-portfolio`가 낸 경로에 쓴다 → `튜토리얼: <경로>` 한 줄 (← 3. 전체 구조)

## 테스트 전략

- 새 테스트는 쓰지 않는다. 「필요한 테스트」 (가)~(바)에 드는 동작이 없다. 저장은 이미 테스트된 `learn_path.py`를 쓴다(`hooks/tests/explain-learn-path.sh`) (← 4. 고른 안과 버린 안)
- step 판정은 `bash hooks/test.sh --since {since}`(문서 묶음). README 표는 기존 `readme-index` 테스트가 본다 (← 테스트 계획)
- 동작 확인은 리뷰 앞 실제 환경 step: 이 하네스 레포로 두 렌즈 튜토리얼을 만들어 로컬 서버로 브라우저에 연다 (← 테스트 계획)

## 배포와 롤백

- 머지 뒤 다음 릴리스에 실린다. 되돌릴 때는 이 PR 커밋을 되돌린다. 데이터 옮기기가 없다. 이미 만든 튜토리얼 HTML은 그대로 열린다 (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 기술 결정

- 아키텍처 지도 규칙 자리를 `skills/tutorial/references/arch-map.md`로. 주체: 트랙(ADR-026). 되돌리기 비싸지 않다(파일 하나 옮기기) (← 4. 고른 안과 버린 안)
- 사람이 부를 때만 돈다(`disable-model-invocation: true`). 주체: 트랙(ADR-026) (← 4. 고른 안과 버린 안)
- 대상은 로컬 폴더 하나. 주소를 받아 내려받지 않는다. 주체: 트랙(ADR-026) (← 4. 고른 안과 버린 안)
- 새 테스트 없음. 주체: 트랙(ADR-026) (← 4. 고른 안과 버린 안)
