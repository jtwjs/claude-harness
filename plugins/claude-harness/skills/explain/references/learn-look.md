# 학습용 화면 모양 규칙

이 파일은 학습용 틀(`assets/learn-template.html`)의 모양 규칙 정본이다. 틀의 `<style>` 첫 블록과 `<script>`가 이 규칙의 구현이다. 둘이 다르면 이 파일이 맞고, 틀을 고친다.

다른 스킬(튜토리얼)도 이 파일을 따른다. 그래서 이 파일은 explain의 층 이름에 묶이지 않는 말로 쓴다. 「답하는 자리」는 그 스킬이 정한 본문 단위(explain은 층, 튜토리얼은 장)를 뜻한다.

범위: 색 · 글꼴 · 그림 카드 · 장 넘기기 · 문항 칸 · 지도 칸 · 체크포인트의 모양과 동작만 다룬다. 무엇을 채우는지는 이 파일을 가리킨 스킬이 정한다. 지도 HTML 꼴은 `references/area-map.md`가 정본이다.

## 색과 글꼴

색은 CSS 변수로만 쓴다. 채우는 쪽은 색 값을 직접 쓰지 않는다.

| 변수 | 값 | 쓰는 곳 |
|---|---|---|
| `--page` | `#0e1116` | 바탕 |
| `--surface` | `#171b22` | 그림 카드 · 장 면 |
| `--surface-2` | `#1f242d` | 카드 안 상자 · 표 머리 |
| `--line` | `#2d3440` | 선 · 테두리 |
| `--text` | `#e9ebf0` | 글자 |
| `--muted` | `#9aa3b2` | 흐린 글자 · 단계 글 번호 |
| `--accent` | `#f2b544` | 강조 · 지금 줄 · 새 상자 테두리 · 「지금」 표시 |
| `--on-accent` | `#1a1406` | 강조색 위 글자 |
| `--ok` | `#4ade80` | 맞음 · 체크 |
| `--bad` | `#f87171` | 고장 · 빨간 X · 틀림 |
| `--code-bg` | `#0a0d12` | 코드 패널 바탕 |
| `--code-hl` | `rgba(242,181,68,.15)` | 코드 지금 줄 바탕 |
| `--code-muted` | `#596273` | 코드 줄 번호 · 코드 패널 머리 |
| `--rail-bg` | `#0b0e13` | 왼쪽 지도 칸 · 넘기기 막대 바탕 |
| `--accent-soft` | `rgba(242,181,68,.15)` | 강조 옅은 바탕 |
| `--ok-soft` | `rgba(74,222,128,.13)` | 맞음 옅은 바탕 |
| `--bad-soft` | `rgba(248,113,113,.14)` | 고장 옅은 바탕 |
| `--new` | `rgba(242,181,68,.28)` | 방금 채운 도착 표 줄 |
| `--cast-1` | `#60a5fa` | 배역 1 |
| `--cast-2` | `#c084fc` | 배역 2 |
| `--cast-3` | `#22d3ee` | 배역 3 |
| `--cast-4` | `#f472b6` | 배역 4 |

- 틀은 이 표의 변수 밖에서 색 값을 쓰지 않는다.
- 배역 색: 요소에 `data-cast="1"`~`"4"`를 달면 그 요소와 안쪽에서 `--cast`가 그 배역 색이 된다. 상자(`.node` · `.fg-b` · `.mnode` · `.meter`)는 왼쪽 띠, 이름 글자(`.who`)는 글자, 표 줄(`.mdt-row`)은 첫 칸 왼쪽 띠, 비유 얼굴(`.fg-face`)은 테두리, 띠 칸(`.fg-seg`) · 두 축 화살표는 바탕 · 선이 그 색이다. 상태 색(맞음 · 고장 · 새 상자)과 같이 보인다.
- 같은 배역 색은 문서 전체에서 같은 개체에만 쓴다. 배역 색을 쓴 곳에는 이름 글자를 같이 둔다.

글꼴은 두 변수로 쓴다.

| 변수 | 값 |
|---|---|
| `--sans` | `-apple-system, BlinkMacSystemFont, "Apple SD Gothic Neo", "Pretendard", "Noto Sans KR", "Segoe UI", sans-serif` |
| `--mono` | `ui-monospace, "SF Mono", SFMono-Regular, Menlo, Consolas, monospace` |

- 글꼴 파일을 싣지 않는다. 외부 요청은 0개다.
- 색만으로 맞음 · 고장을 가르지 않는다. ✓ · ✗ 글자를 같이 둔다.

## 그림 카드

그림 카드는 그림 한 장과 그 그림의 단계를 담는 상자다. 채우는 쪽은 부품을 복사하고 data 속성만 단다. 틀 JS는 바꾸지 않는다.

카드 꼴:

```text
figure.fig[data-steps=N]
  figcaption.fig-title   <b>이름</b> · 하는 일
  .dash .meter           계기판
  .fig-body              그림
  ol.cap > li[data-on]   단계 글
  .fig-ctrl              빈 상자로 둔다. JS가 이전 · 점 · n / N · 다음을 만든다
```

- 그림 제목은 「<b>이름</b> · 하는 일」 꼴로 쓴다.
- 단계가 하나면 `data-steps`를 빼고 `.fig-ctrl`도 뺀다.

부품:

| 클래스 | 무엇 | 언제 쓰나 |
|---|---|---|
| `.flow > .node` (+ 화살표 `.arr`) | 흐름 상자 | 차례로 지나가는 일 · 요청 하나의 길 |
| `.mapfig > .mnode` (+ `.badge`, 잇는 선 `.mlink`) | 지도 그림 | 영역 전체 · 부분끼리의 관계 |
| `.mdt > .mdt-row` (열은 `--tpl` 격자, 칸 `.c`, 칸 번호 `.idx`) | 표 줄 | 데이터 · 상태가 실제 줄로 보여야 할 때. 데이터 꼬임 |
| `.code > .ln[data-n]` (줄 글은 `.t`) | 코드 패널 | 코드와 그림을 한 카드에 두고 지금 줄만 켤 때 |
| `.meter` | 계기판 | 단계마다 바뀌는 숫자를 늘 띄울 때 |
| `.xb` (인라인 SVG) | 빨간 X | 고장 자리 |
| `.zoom` | 확대 창 | 고장 자리를 크게 보일 때 |
| `.cap` | 단계 글 | 단계마다 한 문장 한 사실 |
| `.fg-b` (머리 글 `.fg-k`) | 그림 종류 부품 안 상자 | 아래 `fg-` 부품의 상자 |
| `.fg-dec` (갈래 `.fg-branches`, 갈래 이름 `.fg-br`) | 플로차트 갈림 마름모 | `.flow` 안에서 조건 · 판정이 갈릴 때 |
| `.fg-mind` (가운데 `.fg-mind-c`) | 마인드맵 | 한 개념에 딸린 부분 · 성질 |
| `.fg-lane > .fg-lane-row` (이름 칸 `.fg-lane-who`, 빈 칸 `.fg-gap`, 열 수 `--cols`) | 스윔레인 | 여러 쪽이 차례로 일을 주고받을 때 |
| `.fg-gantt > .fg-gantt-row` (막대 `.fg-bar`, 위치 `--s` · `--e`, 축 `.fg-gantt-axis`) | 간트 차트 | 시간 축 위 겹침 · 기다림 |
| `.fg-quad` (축 이름 `.fg-quad-y` · `.fg-quad-x`) | 2x2 매트릭스 | 두 기준으로 선택지 넷을 가를 때 |
| `.fg-fish` (`.fg-fish-up` · `.fg-fish-spine` · `.fg-fish-down` · `.fg-fish-head`) | 피시본 | 결과 하나에 원인 후보가 여럿 |
| `.fg-tree` (겹 `ul`) | 트리 | 위아래 · 포함 관계 |
| `.fg-sankey` (인라인 SVG, 띠 `.fg-band`, 노드 `.fg-snode`) | 생키 | 양이 갈라지거나 모이는 흐름 |
| `ul.cast > li[data-cast]` (이름 `.who`) | 배역표 | 끝까지 따라갈 주인공 개체 2~4개와 그 색 |
| `.who` | 이름 글자 | 배역 이름. `data-cast`를 달면 글자가 그 배역 색이다 |
| `h2.slide-claim` | 주장형 제목 | 그림 장 맨 위 주장 한 줄. 그림 제목(`figcaption`)과 따로 둔다 |
| `.code .ln > .lb` | 층 배지 | 목적지 코드 줄 앞 층 번호(1 · 2 · 3). 줄이 켜지면(`is-hl`) 배지도 켜진다 |
| `.fg-cast-row > .fg-char` (얼굴 `.fg-face`, 비유 이름 `.fg-role`, 실제 이름표 `.fg-tag`) + 말풍선 `.fg-say` | 비유 그림 | 비유 배역을 얼굴 단 캐릭터로 그리고 말풍선을 단계로 켤 때 |
| `.mdt .c.fg-yes` · `.mdt .c.fg-no` · `.mdt-row.is-hl` | 격자 칸 | 표 줄에서 ✓ · ✗ 칸과 강조한 줄. 칸 안에 ✓ · ✗ 글자를 같이 둔다 |
| `.fg-stack > .fg-stack-row` (이름 `.fg-stack-k`, 띠 `.fg-stack-bar`, 칸 `.fg-seg`, 칸 너비 `--w`) | 띠 | 합이 100%인 몫 |
| `.fg-axes` (인라인 SVG, 축 `.fg-axis`, 축 이름 `.fg-ax-k`, 화살표 `g.fg-arrow`, 점 `.fg-pt`) | 두 축 | 이름 붙은 두 축 위에서 바뀜 · 자리 |
| `.map .map-like` | 「~같다」 | explain 학습용 지도 행의 `~같다: <비유 한 구절>` |

data 속성:

| 속성 | 뜻 |
|---|---|
| `data-steps` | 카드의 단계 수 |
| `data-kind` | 그림 종류. `flowchart` · `mindmap` · `swimlane` · `gantt` · `matrix` · `fishbone` · `tree` · `sankey` · `analogy` · `grid` · `stack` · `axes` · `code` · `map` |
| `data-cast` | 배역 번호 `1`~`4`. 단 요소와 안쪽에 그 배역 색을 먹인다 |
| `data-callback` | 그림 카드(`figure.fig`)에 단다. 값은 문서에서 이 카드보다 앞에 있는 그림 카드 id다. 그 그림을 같은 배치로 다시 부른 카드라는 표시다. 그림 제목 앞에 「↩ 앞 그림 다시」가 붙는다 |
| `data-on` | 그 단계에 보인다. 꼴은 `3` · `2-4` · `4-` · `1,3` |
| `data-hl` | 그 단계에 켠다. 코드 지금 줄 |
| `data-strike` | 그 단계에 취소선을 긋는다. 닿지 않는 코드 줄 |
| `data-bad` | 그 단계에 고장 표시를 한다 |
| `data-vals` | `a\|b\|c` 꼴. 단계마다 계기판 값 |

- 범위 꼴(`data-on` · `data-hl` · `data-strike` · `data-bad`)에는 공백을 쓰지 않는다.
- 그림 종류의 조각과 고르는 규칙은 `references/figure-kinds.md`에 있다. `fg-` 부품 상자에도 단계 엔진 속성과 `.grow`가 그대로 먹는다.
- 인라인 SVG 안 `g` · `path`에도 단계 엔진 속성(`data-on` · `data-hl`)이 먹는다. 두 축 화살표처럼 SVG 조각을 단계로 켤 때 `g[data-on]`을 쓴다.

틀 JS가 붙이는 클래스:

| 클래스 | 붙는 때 |
|---|---|
| `is-off` | 보이지 않을 단계다. 자리는 남는다 |
| `is-new` | 그 단계에 처음 보인다. 새 상자만 밝다 |
| `is-hl` | `data-hl`의 단계다 |
| `is-strike` | `data-strike`의 단계다 |
| `is-bad` | `data-bad`의 단계다 |

- `.grow`가 붙은 상자는 `is-new`가 아니면 흐려진다. 그래서 그림 한 장이 자라면서 새 상자만 밝다.
- 같은 자리를 다른 것으로 바꿔 보일 때는 `.alt`를 붙인다. `.alt`가 `is-off`면 자리도 비운다.
- 고장 단계는 셋을 같이 쓴다: 그림에 빨간 X(`.xb[data-bad]`), 확대 창(`.zoom[data-on]`), 코드 패널의 닿지 않는 줄에 `data-strike`.
- 단계 엔진은 카드가 보일 때 단계 1로 맞춘다.
- 단계가 바뀌면 단계 엔진은 문서에 `lrn:step` 이벤트를 보낸다.

작은 예(흐름 상자 셋이 단계마다 하나씩 보인다):

```html
<figure class="fig" id="fig-flow" data-steps="3">
  <figcaption class="fig-title"><b>요청 길</b> · 요청이 지나가는 차례</figcaption>
  <div class="dash"><span class="meter">지난 상자 <b data-vals="1|2|3">1</b></span></div>
  <div class="fig-body">
    <div class="flow">
      <div class="node grow" data-on="1-">받기</div>
      <span class="arr" data-on="2-">→</span>
      <div class="node grow" data-on="2-">검사</div>
      <span class="arr" data-on="3-">→</span>
      <div class="node grow" data-on="3-">저장</div>
    </div>
  </div>
  <ol class="cap">
    <li data-on="1">요청이 먼저 받기에 닿는다.</li>
    <li data-on="2">받기는 요청을 검사로 넘긴다.</li>
    <li data-on="3">검사를 지난 요청만 저장에 닿는다.</li>
  </ol>
  <div class="fig-ctrl"></div>
</figure>
```

## 한 장씩 넘기기

장은 `.slide`다. 한 화면에 장 하나가 보인다.

뼈대 꼴:

```text
.deck
  aside.rail          빈 상자로 둔다. 틀 JS가 채운다
  main.stage          장(.slide)이 든 칸을 모두 담는다. 긴 장은 이 안에서 스크롤한다
  nav.deck-ctrl       .prev · .pos · .pbar > span · .all · .next
```

- 넷(`.deck` · `aside.rail` · `main.stage` · `nav.deck-ctrl`)이 다 있어야 한 장씩 넘기기가 맞게 돈다. 하나라도 빠지면, 장이 화면에 갇혀 스크롤되지 않거나 넘길 단추가 없다.

- 칸(id가 있는 상자) 안에 장을 하나 이상 둔다.
- 한 장에 그림 카드 하나 또는 글 한 덩어리를 둔다.
- 장 제목은 `data-title`이다. 없으면 장 안 첫 제목을 쓴다.
- CSS 기본은 모든 장이 한 줄기다. 틀 JS가 `html.deck-on`을 켜야 한 장씩 보인다. 그래서 JS가 꺼진 보기와 인쇄는 한 줄기다.
- `.slide`가 하나도 없으면 JS는 `html.deck-on`을 켜지 않는다.

키 동작:

| 누르는 것 | 하는 일 |
|---|---|
| 다음 단추 · → · PageDown · Space | 지금 장에 덜 자란 그림 카드가 있으면 한 단계 키운다. 다 자랐으면 다음 장으로 간다 |
| 이전 단추 · ← · PageUp | 거꾸로 간다. 앞 장으로 가면 그 장 그림은 다 자란 채로 보인다 |
| Home · End | 첫 장 · 끝 장으로 간다 |
| ↓ · ↑ | 지금 장을 위아래로 스크롤한다(`main.stage`). 움직임 줄이기 설정이면 부드럽게 움직이지 않는다 |

- 입력 칸이나 단추에 초점이 있으면 Space는 넘기지 않는다.

넘기기 막대(`nav.deck-ctrl`)에는 다섯이 있다: 이전 · 장 위치(`n / N` + 장 제목) · 진행 막대 · 전체 보기 · 다음.

전체 보기:

- `html.deck-all`이면 모든 장을 한 줄기로 펼친다.
- 전체 보기에서는 장 넘기기 키가 쉰다. 그림 카드 안 이전 · 다음 단추가 보인다.
- 다시 누르면 보던 장으로 돌아간다.
- 찾기(Ctrl+F)와 훑어보기는 전체 보기에서 한다.

안쪽 링크(`a[href^="#"]`):

- 누르면 대상이 든 장으로 간다.
- 퀴즈가 든 장에서 갔으면 「퀴즈로 돌아가기」 단추를 띄운다.
- 대상이 없으면 짧은 알림을 띄운다.
- 처음 열 때 주소에 `#id`가 있으면 그 장으로 연다.

화면 조건:

- 폰 폭(860px 이하)이면, 왼쪽 지도 칸이 위 띠(번호)로 바뀐다. 코드 패널과 그림이 위아래로 선다. 도착 표는 줄마다 세로 카드가 되고, 칸 앞에 열 이름이 붙는다. 가로 넘침이 없다.
- 전체 보기 · 인쇄 · JS 꺼진 보기에서는 그림 카드의 모든 단계가 한꺼번에 보인다. 단계 숨김과 흐림은 한 장씩 보는 화면에서만 쓴다.
- 움직임 줄이기 설정이면, 전환과 애니메이션이 없다.
- 장이 바뀌면, 장 제목을 `aria-live` 자리에 알린다.

## 문항 칸

문항은 `.q[data-n][data-layer]`다. `data-n`은 문서 순서대로 1부터 매긴다. 결과 줄은 모든 `.q[data-n]`을 센다.

꼴:

| 꼴 | 무엇 | 동작 |
|---|---|---|
| `.q[data-answer]` + `.opts button[data-opt]` + `.feedback > p[data-for]` | 객관식 | 고르면 바로 판정(`.verdict`)과 정답 · 고른 보기의 해설을 보인다 |
| 위 꼴 + `data-pre` | 사전 시험 | 고르면 답만 기록하고 고른 보기에 `picked`만 단다. 판정과 해설은 숨긴다 |
| `.pre-reveal[data-q=n]` | 사전 시험 정답 자리 | 이 자리가 든 장이 보이면 문항 n의 글 · 판정 · 해설을 이 자리에 보인다 |
| `.q[data-kind="recall"]` > `textarea.recall-in` · `button.recall-open` · `.model[hidden]` · `.grade[hidden] > button[data-grade]` | 떠올려 쓰기 | 아래 「떠올려 쓰기」 |
| `.q[data-from]` 위 `p.src` | 옮긴 문항(복습) | 원본 꼴(객관식 또는 떠올려 쓰기)과 같다. `data-from`과 `.src`는 원본 파일 이름이다 |

사전 시험:

- 정답 자리의 판정은 「✓ 맞음」 · 「✗ 틀림 · 정답 k번」이다. 안 풀고 정답 장에 오면 「안 풀었음 · 정답 k번」이다.
- 정답 장을 한 번 보면 그 문항은 더 풀 수 없다.
- 한 장씩 보는 화면이 아니면(장 넘기기가 꺼짐 · 전체 보기) 고르는 즉시 정답 자리에 보인다. 풀기 전에는 그 자리에 안내 한 줄을 둔다.

떠올려 쓰기:

- 「펼쳐서 대조」(`.recall-open`)를 누르면 모범 답(`.model`)과 매김 단추(`.grade`)가 보인다. 쓴 글은 그대로 남는다. 빈 채로 눌러도 펼친다.
- 매김 단추 `data-grade="ok"`는 맞음, `data-grade="miss"`는 틀림으로 센다. 누르면 두 단추가 꺼지고 「✓ 맞게 말함」 · 「✗ 놓침」이 붙는다.
- 입력 칸 안에서는 Space · 화살표가 장을 넘기지 않는다.

끝 입력칸과 결과 줄:

- 결과 줄 꼴: `explain 학습용 결과 · <파일 이름> · <맞은 수>/<문항 수> · 틀림 <번호(층 이름)> …` 또는 `… · 틀림 없음`.
- `textarea#reflect`에 글이 있으면 끝에 ` · 후설명: <글>`이 붙는다. 줄바꿈 · 연속 공백은 공백 하나로 바꾸고 앞뒤 공백을 뗀다. 비면 꼬리가 없다.
- 입력할 때마다 결과 줄을 다시 쓴다.
- 브라우저 저장소에 아무것도 남기지 않는다.

## 지도 칸과 체크포인트

문서에 빈 `aside.rail`을 두면 틀 JS가 왼쪽 지도 칸을 채운다. 채우는 쪽은 지도를 문서에 한 번만 쓴다.

- 틀 JS는 `#map ol.map > li`(꼴은 `references/area-map.md`)마다 `.map-q` 글 · `a[href]`를 읽어 한 행씩 둔다.
- 지금 장이 든 자리(행 `a[href]`의 대상)를 가리키는 행에 「지금」을 단다.
- 행을 누르면 그 자리의 첫 장으로 간다.

체크포인트:

- 답하는 자리(층 · 장 묶음) 끝 장에 `button.cp-btn`을 둔다.
- 누르면, 그 단추가 든 자리 id의 도착 표(`table.arrive`) 줄 `tr[data-row=<자리 id>]`를 채운다(`filled`). 방금 채운 줄 하나만 강조한다(`just`).
- 단추는 꺼지고 글이 「✓ 채웠다」로 바뀐다. 지도 행은 건드리지 않는다.

도착 표:

- 열은 「증상 → 더하는 것 → 새 대가 → ~같다」다. 「새 대가」 칸이 빨간 글씨다. 「~같다」 열은 explain 학습용만 둔다.
- 처음에는 빈칸(`.blank`)이다. 체크포인트마다 한 줄 채워진다.

없으면 건너뛴다. 오류를 내지 않는다.

| 없는 것 | 틀 JS가 하는 일 |
|---|---|
| `#map` | 지도 칸에 제목 · 장 위치만 둔다 |
| `table.arrive` | 도착 표 채우기만 건너뛴다 |
| 퀴즈(`.q[data-n]`) | 퀴즈 채점만 건너뛴다 |
| 결과 줄(`#result-line`) | 결과 줄만 건너뛴다 |
| 사전 시험(`.q[data-pre]`) · 정답 자리(`.pre-reveal`) | 객관식은 지금처럼 바로 판정한다. 정답 자리 동작만 건너뛴다 |
| 떠올려 쓰기(`.q[data-kind="recall"]`) | 펼치기 · 매김만 건너뛴다 |
| 끝 입력칸(`#reflect`) | 결과 줄에 꼬리를 붙이지 않는다 |
