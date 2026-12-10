# ARCHITECTURE — efg

> 원문: 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md)(최종본 cacac34). 레포 구조는 루트 `CLAUDE.md` 「구조」 그대로다. 이 기능은 explain 스킬 안에 검사 스크립트 하나를 더하고 틀 · 규칙 글을 고친다 (← 검증 세션)

## 개요

explain 학습용 틀이 배역 색 · 새 그림 부품 CSS와 새 장 뼈대(배역표 · 비유 그림 · 목적지 앵커 · 층 첫 장 · 콜백 · 회수 · 면접 두 장 · 「~같다」 칸)를 갖는다. 규칙 글이 그 뼈대를 채우는 법을 정하고, 저장 뒤 검사 스크립트가 셀 수 있는 규칙을 센다. tutorial · request-map은 틀 첫 `<style>` · `<script>`를 그대로 끼워 쓰므로 새 CSS를 받지만 쓰지 않는다. (← 1. 한 줄 요약 · 맥락)

## 계층 배치

```mermaid
flowchart TB
  subgraph 규칙 글
    SK[explain/SKILL.md]:::chg
    LL[references/learn-look.md]:::chg
    FK[references/figure-kinds.md]:::chg
    AM[references/area-map.md 계약]:::chg
  end
  subgraph 틀
    LT[assets/learn-template.html<br/>첫 style 계약 · 본문 뼈대]:::chg
  end
  subgraph 스크립트
    LC[scripts/learn_check.py 새로]:::new
    LP[scripts/learn_path.py]
  end
  subgraph 끼워 쓰는 스킬 - 고치지 않음
    TU[tutorial]
    RM[request-map]
  end
  SK --> LT
  SK --> LP
  SK --> LC
  LL --> LT
  FK --> LT
  TU -- 첫 style · script 끼움 --> LT
  RM -- 첫 style · script 끼움 --> LT
  TU -- 지도 규칙 --> AM
  classDef new fill:#e6f4ea
  classDef chg fill:#fff4e5
```

- 규칙 글: 에이전트가 무엇을 채우는지 정한다. SKILL은 칸 채우기와 저장 · 검사 순서, learn-look은 색 · 부품 · data 속성, figure-kinds는 종류마다 조각, area-map은 지도 행 꼴이다 (← 3. 전체 구조)
- 틀: 첫 `<style>`에 더하기만 한다(ADR-051 결정 3). 본문 뼈대는 장을 더한다. 칸 id와 순서는 그대로다. 틀 JS는 바뀌지 않는다 (← 우리 칸)
- `learn_check.py`: 결과 HTML을 읽어 여덟 갈래를 센다. 읽기만 한다(ADR-054) (← 4. 고른 안과 버린 안)

## 데이터 흐름

```mermaid
flowchart LR
  A[에이전트: 대상 읽기] --> T[틀 복사 · 채움]
  P[learn_path.py new] -- 저장 경로 --> T
  T --> H[(결과 HTML<br/>저장 폴더)]
  H -. 읽기 .-> C[learn_check.py]
  C -- 종료 0/1/2 · 갈래 줄 --> A2[에이전트: 끝 / 한 번 고침 / 결과 첫 줄에 남은 건수]
```

## 경계 · 의존 방향

- 플러그인 스크립트는 개발 쪽 파일을 불러오지 않는다(루트 `CLAUDE.md` 「구조」) (← 검증 세션)
- `learn_check.py`는 인자로 받은 파일 하나만 읽는다. 틀 · 저장 폴더 · 다른 파일을 열지 않는다 (← 검증 세션)
- tutorial · request-map 글과 틀은 고치지 않는다. area-map의 새 요소는 「explain 학습용만」으로 적는다 (← 우리 칸)

## 상태 관리 규약

- 검사 스크립트는 상태를 남기지 않는다. stdout · stderr · 종료 코드만 낸다 (← 검증 세션)
- 틀 JS는 브라우저 저장소에 아무것도 남기지 않는다(지금 그대로, `learn-look.md:227`) (← 검증 세션)

## 불변 규칙

- 학습용 틀 첫 `<style>` · `<script>`의 기존 클래스 · id · data 속성 · `LRN` 함수 · 이벤트 이름은 바꾸거나 지우지 않는다(ADR-051 결정 3). 예외 하나: 도착 표 「새 대가」 빨간 글씨 선택자를 `td:last-child`에서 `td:nth-of-type(3)`으로 바꾼다. 열이 셋인 옛 결과에서는 같은 칸이다 (← 맥락 · 검증 세션)
- 칸(id가 있는 상자) id와 순서는 그대로다(`SKILL.md:58`) (← 맥락)
- 결과 줄 꼴 · 문항 번호(`data-n`) 매기기 · 분모 11은 그대로다 (← 검증 세션)
- 도착 표는 문서에 하나다. 틀 JS가 첫 `table.arrive`만 채운다(`learn-template.html:1123`) (← 검증 세션)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/skills/explain/scripts/learn_check.py` | 새로. 여덟 갈래 검사 | (← 4. 고른 안과 버린 안) |
| `hooks/tests/explain-learn-check.sh` | 새로. AC-1~8 | (← 테스트 계획) |
| `plugins/claude-harness/skills/explain/assets/learn-template.html` | 첫 `<style>`: 배역 색 변수 · `data-cast` · `h2.slide-claim` · 콜백 표시 · `.lb` · 비유 · 격자 · 띠 · 두 축 · `map-like` · 도착 표 넷째 열. 본문: 새 장 뼈대 | (← 4. 고른 안과 버린 안) |
| `plugins/claude-harness/skills/explain/SKILL.md` | 틀과 층 · 칸 채우기 · 저장과 결과 줄 · 재시도 상한 · 기본값에 일곱 가지와 검사 | (← 6. 목표와 비목표) |
| `plugins/claude-harness/skills/explain/references/learn-look.md` | 색 표에 배역 색 넷, 부품 · data 속성 표에 새 이름, 도착 표 열 | (← 6. 목표와 비목표) |
| `plugins/claude-harness/skills/explain/references/figure-kinds.md` | 종류 표 12개로, 조각 넷(비유 · 격자 · 띠 · 두 축), 콜백 쓰는 법 | (← 4. 고른 안과 버린 안) |
| `plugins/claude-harness/skills/explain/references/area-map.md` | 「~같다」(`span.map-like`)는 explain 학습용만 | (← 4. 고른 안과 버린 안) |

## 요청 하나 따라가기

`/explain 요청 스레드 동시성 학습용으로`를 부르면 이렇게 지난다 (← 3. 전체 구조)

1. 에이전트가 대상을 읽고 배역 2~4개(예: 요청 A · 요청 B · 공유 카운터)와 장난감 입력 하나를 정한다.
2. `learn_path.py new <slug>`로 경로를 받고 틀을 복사한다.
3. 큰 그림 칸에 비유 그림(배역마다 얼굴 단 도형 · 이름표 · 말풍선) · 핵심 · 배역표 · 목적지 앵커(핵심 코드 10줄 이하, 줄마다 층 배지)를 채운다.
4. 층마다 첫 장에 앵커 콜백(그 층 줄만 켬), 그림 장마다 주장형 제목, 원리 · 응용 층에 앞 그림 콜백(같은 배치, 바뀐 점만 단계로)을 채운다. 모든 그림이 같은 배역 색과 장난감 입력을 쓴다.
5. 종합 칸 첫 장들에 층마다 회수 장(앵커 콜백 + 줄 풀이)을 채운다.
6. 저장한 뒤 `learn_check.py <경로>`를 부른다. 종료 1이면 한 번 고쳐 다시 부른다.

## 테스트 전략

- 검사 스크립트는 `hooks/tests/explain-learn-check.sh` 셸 테스트로 덮는다. 레포 「필요한 테스트」 (바) 실제로 겪은 문제(장 글자 1,118 · 1,280자)는 막을 입력과 통과시킬 입력을 둘 다, 나머지 갈래는 갈래마다 걸릴 입력으로 정상 작동을 본다. 바뀐 틀이 검사를 지나는 것도 본다(AC-1) (← 테스트 계획)
- 테스트 파일 이름에 스크립트 파일 이름이 글자로 들어가 `hooks/test-map.tsv`의 `skills/*/scripts/** {mentions}` 줄로 골라진다. 틀 · 글 변경은 `skills/** @docs`로 골라진다. 표는 고치지 않는다 (← 검증 세션)
- 규칙 글은 grep으로(AC-9), SVG 단계 · tutorial 끼움은 headless Chrome으로(AC-11 · AC-12), 끝까지 확인 몫은 실제 환경으로(AC-10) 본다 (← 테스트 계획)

## 배포와 롤백

- 다음 플러그인 릴리스로 나간다. 버전은 이 PR에서 올리지 않는다(릴리스 스크립트 몫) (← 검증 세션)
- 되돌리기: PR 하나를 되돌리면 된다. 검사 스크립트는 새 파일이고 explain 글만 부른다. 틀 CSS는 더하기만 했으므로 되돌려도 tutorial · request-map 결과는 그대로다. 이미 만든 새 꼴 학습용 결과는 옛 CSS로 열면 새 부품 꾸밈만 빠진다 (← 검증 세션)

## ADR 문턱을 못 넘은 결정

- 배역 색은 CSS 변수 넷(`--cast-1~4`)과 `data-cast="1~4"` 속성 하나로 둔다. 이름 글자를 늘 같이 둔다. 주체 트랙 (← 4. 고른 안과 버린 안)
- 배역표와 장난감 입력은 큰 그림 칸 장 하나. 같은 입력은 글 규칙으로만 지킨다. 주체 트랙 (← 4. 고른 안과 버린 안)
- 그림 콜백은 `figure[data-callback]`, 원리 · 응용 층마다 1장 이상(앵커 콜백은 셈에 안 든다). 주체 트랙 (← 4. 고른 안과 버린 안)
- 목적지 앵커는 큰 그림 칸 끝 장 `#fig-anchor`, 층 첫 장 앵커 콜백, 회수 장은 종합 칸 첫 장들(층마다 하나). 주체 트랙 · 회수 장 쪼개기는 사용자(efg-long-slides) (← 4. 고른 안과 버린 안)
- 주장형 제목은 그림 장 맨 위 `h2.slide-claim`. 주체 트랙 (← 4. 고른 안과 버린 안)
- 비유는 모두 비유 그림. 학습용 틀에서 글 비유 단락 `p.analogy`를 뺀다(CSS는 남긴다, ADR-051 결정 3). 주체 트랙 (← 4. 고른 안과 버린 안)
- 「~같다」는 지도 행 `span.map-like`와 도착 표 넷째 열. 주체 트랙 (← 4. 고른 안과 버린 안)
