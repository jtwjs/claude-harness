# ARCHITECTURE — anl: explain 비유 그림을 12살 설명과 같이 그려지게

> 원문: 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md)(최종본) · [PRD.md](PRD.md). 기술 결정은 [ADR.md](ADR.md)의 ADR-057. 줄 번호는 9e52539(0.69.0) 기준이다 (← 검증 세션)

## 개요

explain 학습용의 비유 그림(`figure[data-kind="analogy"]`)에 세 가지를 더한다: 단계마다 12살 단락 조각 · 깨지는 곳 한 줄 · 저장 뒤 렌더 점검. 바뀌는 곳은 explain 스킬 폴더 하나(규칙 글 · 틀 · 검사 스크립트 · 새 렌더 스크립트)와 그 테스트다. 다른 스킬 · 훅 · 지휘 쪽은 바뀌지 않는다 (← 3. 전체 구조)

## 계층 배치

```mermaid
flowchart TB
  subgraph rules["규칙 글 (모델이 읽음)"]
    SK["SKILL.md<br/>칸 채우기 · 저장과 결과 줄 ✏️"]
    FK["references/figure-kinds.md<br/>비유 그림 ✏️"]
    LL["references/learn-look.md<br/>부품 표 ✏️"]
  end
  subgraph tpl["틀 (복사해 채움)"]
    T["assets/learn-template.html<br/>CSS 둘 · 큰 그림 쉬운 말 장 · 비유 조각 셋 ✏️"]
  end
  subgraph scripts["스크립트 (저장 뒤 부름)"]
    LC["scripts/learn_check.py<br/>analogy 갈래 줄 넷 ✏️"]
    LS["scripts/learn_shot.py<br/>새로 만듦 🆕"]
  end
  subgraph tests["하네스 레포 테스트"]
    TC["hooks/tests/explain-learn-check.sh ✏️"]
    TS["hooks/tests/explain-learn-shot.sh 🆕"]
  end
  SK --> T
  SK --> LC
  SK --> LS
  FK --> T
  TC --> LC
  TC --> T
  TS --> LS
```

- 규칙 글: 모델이 학습용을 만들 때 읽는 정본. SKILL은 절차, figure-kinds는 비유 그림 그리는 법과 조각, learn-look은 부품 표다 (← 검증 세션)
- 틀: 모델이 복사해 `<!-- 채움 -->` 자리만 채운다. JS는 바꾸지 않는다 (← 우리 칸)
- 스크립트: 저장한 HTML 하나를 읽기만 한다. `learn_check.py`는 구조를 세고, `learn_shot.py`는 임시 폴더에 PNG를 쓴다 (← 4. 고른 안과 버린 안)
- 의존 방향: 하네스 레포 테스트 → 플러그인 스크립트 · 틀. 플러그인 스크립트는 개발 쪽 파일을 부르지 않는다(루트 CLAUDE.md 「구조」). `learn_shot.py`는 같은 폴더 `learn_check.py`의 HTML 파서를 가져다 쓴다 (← 검증 세션)

## 데이터 흐름

```mermaid
flowchart LR
  H["저장한 학습용 HTML"] -->|읽기만| LC["learn_check.py"]
  LC -->|종료 0| LS["learn_shot.py"]
  H -->|읽기만| LS
  LS -->|"복사본 + 덧붙인 스크립트 sheet.html"| TMP["임시 폴더 explain-shot-*"]
  TMP -->|"127.0.0.1 임시 서버 #anl-shot=i"| CH["Aside (aside repl)"]
  CH -->|"그림 i의 PNG(base64)"| LS
  LS -->|"NN-id.png"| TMP
  LS -->|PNG 경로 한 줄씩| M["모델: PNG 보고 점검 목록"]
  M -->|걸림 · 고침 1번| H
```

- 입력 HTML은 어느 스크립트도 고치지 않는다. 고치는 쪽은 모델(한 번)이다 (← 8. 상황별 동작)
- PNG 하나는 비유 그림 하나다. 맨 위에 같은 칸 12살 단락, 그 아래 단계 1 · 2 · … 의 그림을 위에서 아래로 쌓는다. 단계는 틀의 `LRN.setStep`으로 바꾼다(`assets/learn-template.html:1370-1397`) (← 8. 상황별 동작 · 맥락)

## 경계 · 의존 방향

- 플러그인 → 개발 쪽 의존 없음. `learn_shot.py`는 표준 파이썬 + 같은 폴더 `learn_check.py`만 가져온다 (← 우리 칸)
- `learn_shot.py`는 저장 폴더 · 레포 · 설정 파일 · 세컨드브레인에 쓰지 않는다. 쓰는 곳은 `tempfile.mkdtemp(prefix="explain-shot-")`가 만든 폴더 하나다 (← 11. 공통 관심사)
- 렌더는 Aside(`aside repl`, 시크릿 창)로 한다. 임시 폴더는 렌더하는 동안만 127.0.0.1 임의 포트로 띄운다. Aside가 없거나 실패하면 종료 3이고 다른 브라우저로 넘어가지 않는다 (← 지휘 전달 · step 5)

## 상태 관리 규약

- 상태 없음. 두 스크립트 모두 한 번 부르면 끝난다. 임시 폴더는 지우지 않는다(모델이 PNG를 읽어야 해서). 시스템 임시 폴더 정리에 맡긴다 (← 검증 세션)

## 불변 규칙

- 12살 단락(`p.kid`)은 실제 이름으로 쓴다. 비유 말은 비유 그림 안에만 둔다(2026-12-10 결정 그대로) (← 맥락 · 4. 고른 안과 버린 안)
- 비유 그림(콜백 제외)의 쉬운 말 조각을 차례대로 이으면(공백 무시) 같은 칸 12살 단락과 글자가 같다 (← 4. 고른 안과 버린 안)
- 0.67.0 규칙(장면 고르기 · 배치 규칙 · 사물 · 다리 · 옛 틀 금지 · 뼈대 같음 검사)은 그대로다 (← 우리 칸)
- 틀 JS는 바꾸지 않는다. 장 · 그림 카드를 더하는 일만 한다(SKILL 「틀과 층」 2) (← 우리 칸)
- 검사 · 렌더 스크립트는 입력 HTML을 고치지 않는다 (← 8. 상황별 동작)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/skills/explain/scripts/learn_check.py` | `analogy` 갈래에 줄 넷: 깨지는 곳 없음 · 쉬운 말 조각 없는 단계 · 조각을 이으면 12살 단락과 다름 · 같은 칸에 12살 단락 없음. 독스트링 갈래 설명 | (← 8. 상황별 동작) |
| `plugins/claude-harness/skills/explain/scripts/learn_shot.py` | 새 파일. 비유 그림마다 PNG. 종료 0 · 2 · 3 | (← 4. 고른 안과 버린 안 · 8. 상황별 동작) |
| `plugins/claude-harness/skills/explain/assets/learn-template.html` | CSS `.kid-echo` · `.fg-limit` · 큰 그림 「큰 그림 · 쉬운 말」 장 · 비유 조각 셋에 조각 · 깨지는 곳 자리 | (← 4. 고른 안과 버린 안) |
| `plugins/claude-harness/skills/explain/SKILL.md` | 칸 채우기(설명 칸 · 12살 비유 · 큰 그림 칸) · 틀과 층 5 · 저장과 결과 줄(렌더 점검) · 범위 · 재시도 상한 · 기본값 · 보고 형식 | (← 4. 고른 안과 버린 안 · 8. 상황별 동작) |
| `plugins/claude-harness/skills/explain/references/figure-kinds.md` | 「비유 그림」 장면 고르기(12살 단락을 조각으로) · 단계 글 꼴 · 깨지는 곳 · 렌더 뒤 점검 목록 · 조각 HTML | (← 4. 고른 안과 버린 안) |
| `plugins/claude-harness/skills/explain/references/learn-look.md` | 부품 표 비유 그림 줄에 `.kid-echo` · `.fg-limit` | (← 검증 세션) |
| `hooks/tests/explain-learn-check.sh` | 견본에 조각 · 깨지는 곳 · 칸마다 12살 단락. AC-1 · AC-2 테스트 | (← 테스트 계획) |
| `hooks/tests/explain-learn-shot.sh` | 새 파일. AC-5 · AC-6 테스트 | (← 테스트 계획) |
| `docs/glossary.md` | 쉬운 말 조각 · 깨지는 곳 줄 · 렌더 점검 | (← 검증 세션) |
| 버전 세 곳 · `docs/changes/0.70.0.md` | 0.70.0 | (← 우리 칸) |

## 요청 하나 따라가기

입력: 저장한 학습용 `x.html`(비유 그림 셋: `#fig-analogy` · `#fig-concept-analogy` · `#fig-principle-analogy`) (← 검증 세션)

1. 모델이 `learn_check.py x.html`을 부른다. `analogy` 갈래가 비유 그림마다 같은 칸(`#big` 또는 `section.layer`)의 첫 `p.kid`를 찾고, `.cap li`마다 `span.kid-echo` 글을 공백을 빼고 이어 `p.kid` 글(공백 뺌)과 비교한다. `p.fg-limit` 글이 있는지 본다. 다 맞으면 종료 0 (← 8. 상황별 동작)
2. 모델이 `learn_shot.py x.html`을 부른다. 스크립트가 Aside를 찾고, 임시 폴더에 `sheet.html`(원본 + 덧붙인 스타일 · 스크립트)을 쓴다. 임시 폴더를 127.0.0.1에 띄우고 Aside를 한 번 불러, 비유 그림 i마다 `sheet.html#anl-shot=i`를 열어 상자 높이를 재고 창을 그 높이로 키워 찍는다. 받은 PNG를 `NN-<그림 id>.png`로 쓰고 경로를 한 줄씩 낸다 (← 8. 상황별 동작)
3. 덧붙인 스크립트는 장 넘기기를 끄고, 그림 i를 단계 수만큼 복제해 단계 k마다 `LRN.setStep(복제, k)`를 부르고, 맨 위에 같은 칸 12살 단락을 둔다 (← 맥락)
4. 모델이 PNG를 읽고 점검 목록 다섯을 본다. 걸린 것이 있으면 HTML을 한 번 고치고 1 · 2를 한 번 더 돈다 (← 8. 상황별 동작)

## 테스트 전략

- `learn_check.py`: 견본(모든 갈래를 지나는 최소 꼴)에서 한 곳만 바꾼 입력으로 줄을 본다. 새 줄 넷 중 대표 둘(깨지는 곳 없음 · 조각 차례 바뀜)만 테스트한다(하네스 레포 「필요한 테스트」 3) (← 테스트 계획)
- 틀을 그대로 넘기면 `analogy:` 줄만 나온다는 기존 테스트가 새 틀 자리를 같이 지킨다 (← 테스트 계획)
- `learn_shot.py`: Aside 없음 · 호출 실패(가짜 실행 파일)는 종료 3 · PNG 0, 정상(PNG 개수 · 입력 무변경), 잘린 PNG를 내지 않음 · 높이 상한 종료 2. 실제 렌더 케이스는 테스트가 Aside를 따로 한 번 찔러 봐서 안 될 때만 통과로 세지 않고 「건너뜀」 한 줄을 찍는다. Aside가 되는데 learn_shot이 종료 3이면 실패다(종료 3에 우리 REPL 스크립트 오류도 들기 때문, 리뷰 2회차 🟡) (← 테스트 계획 · 검증 세션)
- 새 판 실제 환경 확인은 테스트가 아니라 측정 step이다(AC-7 · AC-8) (← 테스트 계획)

## 배포와 롤백

- 0.70.0 릴리스에 실린다. 되돌리기는 이 PR revert 하나다. 이미 저장한 학습용은 CSS를 파일 안에 들고 있어 영향이 없다 (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 기술 결정

- 렌더는 Aside 호출 한 번에 비유 그림마다 재고(상자 아래 끝 · 펼친 복제 수) 창을 그 높이로 키워 찍는다. 창 높이를 단계 수로만 정하면 마지막 단계가 잘린 PNG가 통과로 나온다(리뷰 🟡, step 5). 한 번에 다 찍는 길(긴 페이지 한 장)은 그림이 작아져 모델이 겹침을 보기 어렵다. 결정 주체: 검증 세션 (← 검증 세션)
- 검사가 두 번 걸린 채 끝나면 렌더하지 않는다. 결과 첫 줄 「학습용 검사 남음」이 이미 사람에게 넘긴다. 결정 주체: 검증 세션 (← 검증 세션)
- 테스트용 Aside 경로 칸은 환경 변수 `CLAUDE_EXPLAIN_SHOT_ASIDE` 하나다(step 5에서 `CLAUDE_EXPLAIN_SHOT_BROWSER`를 바꿈). 값이 있으면 그 경로만 쓰고, 실행 파일이 아니면 Aside 없음으로 본다. 결정 주체: 검증 세션(지금 `CLAUDE_EXPLAIN_LEARN_CONFIG`와 같은 꼴) (← 검증 세션)
