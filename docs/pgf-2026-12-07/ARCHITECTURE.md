# ARCHITECTURE — pgf

> 원문은 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md)(최종본 a1f1899)다. 경로는 `plugins/claude-harness/` 기준이다. 줄 번호는 65c3783 기준이다. (← 검증 세션)

## 개요

코드가 아니라 스킬 글 · 규칙 파일 · HTML 틀을 바꾼다. 층은 tv4 그대로다: 스킬 글(무엇을 채우나) → 규칙 파일(지도) → 틀(HTML 뼈대 · CSS) → 저장 스크립트(경로). 바뀌는 칸은 튜토리얼 스킬 글 · 페이지 지도 규칙(새로) · 튜토리얼 틀이다. 아키텍처 지도 규칙 · 영역 지도 규칙 · 학습용 틀 · 저장 스크립트는 바뀌지 않는다. (← 3. 전체 구조)

## 계층 배치

```mermaid
flowchart TB
  TS[tutorial/SKILL.md<br/>페이지 지도 장 줄 · 끝 기준]:::chg
  PM[tutorial/references/page-map.md<br/>새로: 세기 · 묶기 · 표 다섯 칸 · 화살표 · 연관 페이지]:::chg
  AM[tutorial/references/arch-map.md<br/>바뀌지 않음 · rqm과 같이 씀]
  AR[explain/references/area-map.md<br/>바뀌지 않음]
  TT[tutorial/assets/tutorial-template.html<br/>페이지 지도 장 칸 더함 · data-part 표시]:::chg
  RM[request-map/SKILL.md<br/>틀을 같이 씀 · data-part로 페이지 지도 몫을 지움]:::chg
  LT[explain/assets/learn-template.html<br/>style 첫 블록 · script]
  LP[explain/scripts/learn_path.py]
  TS --> PM
  PM -. 화살표 증거 · 주장 규칙을 빌림 .-> AM
  TS --> AM
  TS --> AR
  TS --> TT
  TT -. 채울 때 넣음 .-> LT
  TS --> LP
  RM -. 틀 복사 .-> TT
  classDef chg stroke-width:3px
```

- 스킬 글: 앱 화면이 있을 때 페이지 지도 장을 둔다는 줄과 규칙 파일 가리키기만 더한다. 자세한 규칙은 규칙 파일에 둔다 (← 6. 목표와 비목표)
- 페이지 지도 규칙: 이 장의 규칙 정본이다. 이동 화살표의 증거 · 「주장」은 아키텍처 지도 규칙을 가리켜 같은 뜻으로 쓴다. 그 파일은 고치지 않는다 (← 4. 고른 안과 버린 안)
- request-map 글: 틀을 복사해 쓰는 다른 스킬이다. 지울 칸을 틀의 고정 표시 `data-part="page-map"`으로 가리키게 한 줄을 고쳤다(지휘 승인). 같은 파일의 `.env.example` 두 줄은 사용자 결정을 지휘가 이 트랙 PR에 실은 것이고 페이지 지도와 상관없다 (← 검증 세션)
- 틀: 페이지 지도 장 칸과 그 CSS를 더한다. 있는 부품(`.two` · `.l` · `.r` · `.slide.wide` · `.ch-foot` · `.chap` · `.mnode` 등)은 그대로 쓰고 이름을 바꾸지 않는다 (← 우리 칸)

## 데이터 흐름

```mermaid
flowchart LR
  IN[/레포 경로 · 렌즈 · 제품 재료/] --> R[읽기<br/>README · 문서 · git log · 코드]
  R --> PG{앱 화면?}
  PG -- 예 --> PC[페이지 세기<br/>페이지 폴더 · 앱 폴더 · 라우트 설정]:::chg
  PC --> NV[이동 호출 찾기<br/>경로 상수 · 링크 · 리다이렉트]:::chg
  PC --> API[연관 페이지 찾기<br/>본문 → 이름 단위 → API 호출 줄]:::chg
  NV --> F
  API --> F
  PG -- 아니오 --> F[틀 복사 · 채움]
  F --> P[learn_path.py new]
  P --> O[(HTML 한 장)]
  classDef chg stroke-width:3px
```

## 요청 하나 따라가기

견본 꼴의 페이지 하나(가린 이름 `/items/[id]`)로 연관 페이지를 찾는 길이다. (← 8. 상황별 동작)

1. 페이지 파일 `pages/items/[id].tsx`가 본문에 `ItemView`를, 레이아웃(`getLayout`)에 `AppLayout`을 쓴다. `AppLayout`은 따라가지 않는다
2. `ItemView`는 `@views/item` 배럴에서 온다. 배럴 `index.ts`의 `export { ItemView } from './ui/ItemView'`로 정의 파일을 찾는다
3. `ui/ItemView.tsx` → `@entities/item`의 `useItemQuery` → 정의 파일 `api/useItemQuery.ts`가 `fetchItem`을 부른다(`파일:줄`). 여기서 멈춘다
4. 다른 페이지 `pages/boards/[id].tsx`도 같은 길로 `fetchItem`에 닿으면, 두 페이지는 서로 연관 페이지이고 API 이름은 `fetchItem`이다

## 경계 · 의존 방향

- 튜토리얼 → explain 규칙 · 틀 · 저장 스크립트를 읽는다. explain은 튜토리얼 파일을 읽지 않는다 (← 검증 세션)
- 페이지 지도 규칙 → 아키텍처 지도 규칙을 가리킨다(읽기). 아키텍처 지도 규칙은 페이지 지도 규칙을 모른다 (← 4. 고른 안과 버린 안)
- 플러그인 글은 하네스 레포 개발 쪽 파일을 가리키지 않는다(루트 `CLAUDE.md` 의존 방향) (← 검증 세션)

## 상태 관리 규약

저장하는 상태가 없다. 결과는 HTML 한 장이고, 틀 JS는 tv4 그대로다. (← 11. 공통 관심사)

## 불변 규칙

- 장 순서(1장 Why → 2장 큰 그림 → What 0개 이상 → How 1개 이상)를 깨지 않는다. 페이지 지도 장은 What의 첫 장이다 (← 3. 전체 구조)
- 튜토리얼 틀의 있는 부품 이름(class · id · 칸 이름)을 바꾸거나 지우지 않는다(rqm 트랙이 가리킨다) (← 우리 칸)
- 아키텍처 지도 규칙 · 영역 지도 규칙 파일을 고치지 않는다 (← 우리 칸)
- 대상 레포 · 제품 재료는 읽기만 한다. HTML에 절대 경로 · 홈 경로 · 사람 이름을 넣지 않는다(tv4 「지키는 것」 그대로) (← 11. 공통 관심사)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `skills/tutorial/references/page-map.md` | 새로 쓴다. 범위 · 페이지 세기 · 묶기 · 페이지 흐름 그림 · 페이지 표 다섯 칸 · 이동 화살표 증거 · 연관 페이지 찾는 법 · 상황별 글 · 끝 기준 · 기본값 | 6. 목표와 비목표 |
| `skills/tutorial/SKILL.md` | 「읽기 순서와 장」에 페이지 지도 장 줄(앱 화면이 있으면 큰 그림 다음, What의 한 종류, 없으면 두지 않음)과 규칙 파일 가리키기 · 「장 꼴」 3번에 페이지 지도 장 중심 화면 · 끝 기준에 조건 하나 | 6. 목표와 비목표 |
| `skills/tutorial/assets/tutorial-template.html` | 페이지 지도 장 칸(들어가기 · 페이지 흐름 그림 · 묶음 2단 화면 · 결정 카드 · 점선 한 줄)과 CSS · 전체 지도 장 흐름 그림 · 장 카드 · 지도 행 · 한 줄 이야기에 페이지 지도 칸을 더한다. 있는 부품은 바꾸지 않는다 | 6. 목표와 비목표 |

## 테스트 전략

새 자동 테스트는 없다. 「필요한 테스트」(`docs/test-trim-2026-11-30/ADR.md`)에 드는 동작을 더하지 않는다. 스킬 글 · 틀이 바뀌면 문서 묶음 테스트가 돈다(`hooks/test-map.tsv`). step마다 글자 검사(grep 줄 수)로 판정하고, 마지막에 실제 환경 step(새 맥락 에이전트가 견본 대상 레포로 다시 만들고 검증 세션이 브라우저로 본다)으로 AC-1~9를 확인한다. AC-10은 사람 몫이다. (← 테스트 계획)

## 배포와 롤백

- 배포: PR 머지 → 다음 릴리스에 플러그인 설치본으로 간다. 이미 만든 HTML은 바뀌지 않는다 (← 12. 배포와 롤백)
- 롤백: 이 PR을 되돌린다. 새 파일 하나가 빠지고 스킬 글 · 틀이 tv4로 돌아간다. 저장 데이터 · 설정이 없다 (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 기술 결정

- 문서 틀 · 404 · 개발용 페이지는 흐름 그림에서 빼고 「뺀 페이지」 한 줄로 적는다. 결정 주체: 트랙 (← 9. 열린 질문과 누가 정하나)
- 모노레포면 Why 장이 말한 중심 앱 하나만 쓴다. 결정 주체: 트랙 (← 9. 열린 질문과 누가 정하나)
- 학습용도 페이지 지도 장을 두고 12살 단락을 넣는다. 결정 주체: 트랙 (← 9. 열린 질문과 누가 정하나)
- 묶음 안 같은 API는 한 줄, 다른 묶음 전부면 묶음 이름 하나로 쓴다. 결정 주체: 트랙 (← 9. 열린 질문과 누가 정하나)
