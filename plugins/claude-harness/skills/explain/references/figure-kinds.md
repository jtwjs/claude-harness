# 그림 종류 고르기와 조각

이 파일은 학습용 그림 카드에 넣을 그림 종류를 고르는 규칙과 종류마다 복사할 HTML 조각을 담는다. 다른 스킬(튜토리얼)도 이 조각을 쓸 수 있다. 카드 꼴 · 색 · 단계 엔진 · 부품 모양의 정본은 `references/learn-look.md`다. 둘이 다르면 그 파일이 맞다.

## 고르는 규칙

- 학습용은 큰 그림 칸 · 개념 층 · 원리 층에 실물 단계 그림(`trace`)을 하나씩 꼭 둔다. 비유 그림(`analogy`)은 선택이다(아래 「비유 그림」의 기준).
- 분야에 정석 그림이 있으면(이벤트 루프 · TCP 핸드셰이크 · React 렌더 단계 등) 큰 그림 실물 장을 그 배치로 그린다. 상자 이름과, 값이 옮겨 가는 방향을 정석의 상자 · 화살표와 맞춘다. 정석의 이름과 이 레포 코드의 이름이 다르면, 상자 이름은 정석의 이름으로 쓰고 코드 이름은 값 조각이나 단계 글에 쓴다. 정석 그림이 없거나 있는지 애매하면 이 규칙 없이 지금대로 그리고, 정석을 지어내지 않는다.
- 층(답하는 자리)마다 아래 종류 중 하나 이상을 설명 그림으로 그린다. 실물 단계 그림도 이 셈에 들고, 그 층 설명 그림 하나로 센다.
- HTML 한 장 전체에서 서로 다른 종류를 3개 이상 쓴다. 같은 종류만 되풀이하지 않는다.
- `code`(코드 패널) · `map`(지도 그림)은 셈에 들지 않는다. 써도 되지만 셈에 드는 종류를 대신하지 않는다.
- 종류는 내용에 맞게 고른다. 아래 「언제 쓰나」가 맞지 않으면 다른 종류를 고른다.
- 카드마다 `figure.fig`에 `data-kind`를 단다.
- 애매하면 차례가 있는 내용은 `flowchart`, 부분이 여럿인 내용은 `tree`로 간다.

| `data-kind` | 종류 | 셈 |
|---|---|---|
| `flowchart` | 플로차트 | 든다 |
| `mindmap` | 마인드맵 | 든다 |
| `swimlane` | 스윔레인 | 든다 |
| `gantt` | 간트 차트 | 든다 |
| `matrix` | 2x2 매트릭스 | 든다 |
| `fishbone` | 피시본 | 든다 |
| `tree` | 트리 | 든다 |
| `sankey` | 생키 | 든다 |
| `trace` | 실물 단계 그림 | 든다 |
| `analogy` | 비유 그림 | 든다 |
| `grid` | 격자 | 든다 |
| `stack` | 띠(합 100%) | 든다 |
| `axes` | 두 축 | 든다 |
| `code` | 코드 패널 | 안 든다 |
| `map` | 지도 그림 | 안 든다 |

조각 공통:

- 상자는 `.fg-b`다. 작은 머리 글은 `.fg-k`다. 상자에 `.grow` · `data-on` · `data-hl` · `data-bad` · `.ok`를 그대로 단다. 고장 자리는 `.xb[data-bad]`를 상자 안에 둔다.
- 배역표(`ul.cast`)의 개체를 그린 상자 · 표 줄 · 계기판 · 띠 칸에는 같은 `data-cast`를 달고 이름 글자를 같이 둔다.
- 그림 장 맨 위(그림 카드 밖)에 주장형 제목 `h2.slide-claim` 한 줄을 둔다.
- 단계가 하나면 `data-steps` · `data-on` · `.fig-ctrl`을 뺀다.
- `<!-- 채움 -->` 자리만 바꾼다. 색 값을 쓰지 않는다.

## 플로차트 (`flowchart`)

- 언제 쓰나: 차례로 지나가는 일에 갈림(조건 · 판정)이 있을 때.
- 쓰지 않을 때: 갈림 없이 한 줄로 지나가기만 하면 `.flow`만 쓴다(그래도 `data-kind="flowchart"`).

```html
<figure class="fig" id="fig-flowchart" data-kind="flowchart" data-steps="3">
  <figcaption class="fig-title"><b><!-- 채움: 이름 --></b> · <!-- 채움: 하는 일 --></figcaption>
  <div class="fig-body">
    <div class="flow">
      <div class="node grow" data-on="1-"><span class="node-k"><!-- 채움 --></span><b><!-- 채움: 시작 --></b></div>
      <svg class="arr" data-on="2-" viewBox="0 0 36 16" aria-hidden="true"><path d="M2 8h29M25 2l7 6-7 6"/></svg>
      <div class="fg-dec grow" data-on="2-" data-hl="2"><!-- 채움: 판정 질문? --></div>
      <svg class="arr" data-on="3-" viewBox="0 0 36 16" aria-hidden="true"><path d="M2 8h29M25 2l7 6-7 6"/></svg>
      <div class="fg-branches" data-on="3-">
        <div><span class="fg-br">예</span><div class="node grow ok" data-on="3-"><b>✓ <!-- 채움 --></b></div></div>
        <div><span class="fg-br">아니요</span><div class="node grow" data-on="3-" data-bad="3"><svg class="xb" data-bad="3" viewBox="0 0 20 20" aria-hidden="true"><path d="M5.5 5.5l9 9M14.5 5.5l-9 9"/></svg><b>✗ <!-- 채움 --></b></div></div>
      </div>
    </div>
  </div>
  <ol class="cap">
    <li data-on="1"><!-- 채움 --></li>
    <li data-on="2"><!-- 채움 --></li>
    <li data-on="3"><!-- 채움 --></li>
  </ol>
  <div class="fig-ctrl"></div>
</figure>
```

## 마인드맵 (`mindmap`)

- 언제 쓰나: 한 개념에 딸린 부분 · 성질을 한눈에 보일 때(큰 그림 장에 잘 맞는다).
- 쓰지 않을 때: 부분끼리 차례나 위아래가 있으면 `flowchart` · `tree`를 쓴다.

```html
<figure class="fig" id="fig-mindmap" data-kind="mindmap">
  <figcaption class="fig-title"><b><!-- 채움: 이름 --></b> · <!-- 채움: 하는 일 --></figcaption>
  <div class="fig-body">
    <div class="fg-mind">
      <div class="fg-b fg-mind-c"><!-- 채움: 가운데 개념 --></div>
      <div class="fg-b"><span class="fg-k"><!-- 채움 --></span><b><!-- 채움: 가지 1 --></b></div>
      <div class="fg-b"><span class="fg-k"><!-- 채움 --></span><b><!-- 채움: 가지 2 --></b></div>
      <div class="fg-b"><span class="fg-k"><!-- 채움 --></span><b><!-- 채움: 가지 3 --></b></div>
      <div class="fg-b"><span class="fg-k"><!-- 채움 --></span><b><!-- 채움: 가지 4 --></b></div>
    </div>
  </div>
</figure>
```

- 가지는 8개까지 둔다. 가운데 상자는 늘 첫 자리에 둔다.

## 스윔레인 (`swimlane`)

- 언제 쓰나: 여러 쪽(브라우저 · 서버 · DB 같은)이 차례로 일을 주고받을 때. 누가 무엇을 맡는지가 핵심일 때.
- 쓰지 않을 때: 맡는 쪽이 하나뿐이면 `flowchart`를 쓴다.

```html
<figure class="fig" id="fig-swimlane" data-kind="swimlane" data-steps="3">
  <figcaption class="fig-title"><b><!-- 채움: 이름 --></b> · <!-- 채움: 하는 일 --></figcaption>
  <div class="fig-body">
    <div class="fg-lane" style="--cols: 3">
      <div class="fg-lane-row">
        <span class="fg-lane-who"><!-- 채움: 맡는 쪽 1 --></span>
        <div class="fg-b grow" data-on="1-"><!-- 채움: 단계 1 --></div>
        <span class="fg-gap"></span>
        <div class="fg-b grow" data-on="3-"><!-- 채움: 단계 3 --></div>
      </div>
      <div class="fg-lane-row">
        <span class="fg-lane-who"><!-- 채움: 맡는 쪽 2 --></span>
        <span class="fg-gap"></span>
        <div class="fg-b grow" data-on="2-" data-hl="2"><!-- 채움: 단계 2 --></div>
        <span class="fg-gap"></span>
      </div>
    </div>
  </div>
  <ol class="cap">
    <li data-on="1"><!-- 채움 --></li>
    <li data-on="2"><!-- 채움 --></li>
    <li data-on="3"><!-- 채움 --></li>
  </ol>
  <div class="fig-ctrl"></div>
</figure>
```

- 줄마다 이름 칸 하나와 `--cols`개의 칸을 둔다. 빈 칸은 `.fg-gap`이다.

## 간트 차트 (`gantt`)

- 언제 쓰나: 시간 축 위에서 일이 겹치거나 기다리는 것을 보일 때(병렬 요청 · 타임아웃 · 잠금 대기).
- 쓰지 않을 때: 길이 · 겹침이 상관없고 차례만 중요하면 `flowchart`를 쓴다.

```html
<figure class="fig" id="fig-gantt" data-kind="gantt" data-steps="2">
  <figcaption class="fig-title"><b><!-- 채움: 이름 --></b> · <!-- 채움: 하는 일 --></figcaption>
  <div class="fig-body">
    <div class="fg-gantt">
      <div class="fg-gantt-row"><span class="fg-gantt-k"><!-- 채움: 일 1 --></span><div class="fg-gantt-track"><span class="fg-bar grow" data-on="1-" style="--s: 0; --e: 40"><!-- 채움 --></span></div></div>
      <div class="fg-gantt-row"><span class="fg-gantt-k"><!-- 채움: 일 2 --></span><div class="fg-gantt-track"><span class="fg-bar grow" data-on="2-" data-bad="2" style="--s: 30; --e: 95"><!-- 채움 --></span></div></div>
      <div class="fg-gantt-row"><span class="fg-gantt-k"></span><div class="fg-gantt-axis"><span>0</span><span><!-- 채움: 가운데 눈금 --></span><span><!-- 채움: 끝 눈금 --></span></div></div>
    </div>
  </div>
  <ol class="cap">
    <li data-on="1"><!-- 채움 --></li>
    <li data-on="2"><!-- 채움 --></li>
  </ol>
  <div class="fig-ctrl"></div>
</figure>
```

- `--s` · `--e`는 0~100이다. 축 눈금은 실제 단위(ms · 초)로 쓴다.

## 2x2 매트릭스 (`matrix`)

- 언제 쓰나: 두 기준으로 선택지 넷을 가를 때(예: 읽기 많음/적음 × 일관성 필요/불필요).
- 쓰지 않을 때: 기준이 하나거나 선택지가 둘이면 고르는 표(`.choose`)를 쓴다.

```html
<figure class="fig" id="fig-matrix" data-kind="matrix">
  <figcaption class="fig-title"><b><!-- 채움: 이름 --></b> · <!-- 채움: 하는 일 --></figcaption>
  <div class="fig-body">
    <div class="fg-quad">
      <span class="fg-quad-y"><!-- 채움: 세로 축 이름(아래 → 위) --></span>
      <div class="fg-b"><span class="fg-k"><!-- 채움: 위 · 왼쪽 --></span><b><!-- 채움 --></b></div>
      <div class="fg-b" data-hl="1"><span class="fg-k"><!-- 채움: 위 · 오른쪽 --></span><b><!-- 채움 --></b></div>
      <div class="fg-b"><span class="fg-k"><!-- 채움: 아래 · 왼쪽 --></span><b><!-- 채움 --></b></div>
      <div class="fg-b"><span class="fg-k"><!-- 채움: 아래 · 오른쪽 --></span><b><!-- 채움 --></b></div>
      <span class="fg-quad-x"><!-- 채움: 가로 축 이름(왼쪽 → 오른쪽) --></span>
    </div>
  </div>
</figure>
```

- 지금 다루는 경우가 든 칸에 `data-hl="1"`을 단다(단계가 하나여도 켜진다).

## 피시본 (`fishbone`)

- 언제 쓰나: 결과(장애 · 증상) 하나에 원인 후보가 여럿일 때. 디버깅 · 장애 원인 가르기.
- 쓰지 않을 때: 원인이 하나로 이어지는 사슬이면 `flowchart`를 쓴다.

```html
<figure class="fig" id="fig-fishbone" data-kind="fishbone" data-steps="2">
  <figcaption class="fig-title"><b><!-- 채움: 이름 --></b> · <!-- 채움: 하는 일 --></figcaption>
  <div class="fig-body">
    <div class="fg-fish">
      <div class="fg-fish-up">
        <div class="fg-b grow" data-on="1-"><span class="fg-k"><!-- 채움: 원인 갈래 --></span><b><!-- 채움 --></b></div>
        <div class="fg-b grow" data-on="1-"><span class="fg-k"><!-- 채움 --></span><b><!-- 채움 --></b></div>
      </div>
      <div class="fg-fish-spine"></div>
      <div class="fg-fish-down">
        <div class="fg-b grow" data-on="1-"><span class="fg-k"><!-- 채움 --></span><b><!-- 채움 --></b></div>
        <div class="fg-b grow" data-on="2-" data-bad="2"><svg class="xb" data-bad="2" viewBox="0 0 20 20" aria-hidden="true"><path d="M5.5 5.5l9 9M14.5 5.5l-9 9"/></svg><span class="fg-k"><!-- 채움 --></span><b>✗ <!-- 채움: 진짜 원인 --></b></div>
      </div>
      <div class="fg-b fg-fish-head"><!-- 채움: 결과(증상) --></div>
    </div>
  </div>
  <ol class="cap">
    <li data-on="1"><!-- 채움: 후보를 늘어놓는다 --></li>
    <li data-on="2"><!-- 채움: 진짜 원인을 짚는다 --></li>
  </ol>
  <div class="fig-ctrl"></div>
</figure>
```

- 위 · 아래 줄에 원인 칸을 2~3개씩 둔다.

## 트리 (`tree`)

- 언제 쓰나: 위아래(포함 · 상속 · 폴더 · DOM · 호출) 관계를 보일 때.
- 쓰지 않을 때: 부분끼리 위아래가 없으면 `mindmap`을 쓴다.

```html
<figure class="fig" id="fig-tree" data-kind="tree" data-steps="2">
  <figcaption class="fig-title"><b><!-- 채움: 이름 --></b> · <!-- 채움: 하는 일 --></figcaption>
  <div class="fig-body">
    <ul class="fg-tree">
      <li><span class="fg-b"><!-- 채움: 뿌리 --></span>
        <ul>
          <li><span class="fg-b grow" data-on="1-"><!-- 채움: 가지 1 --></span>
            <ul>
              <li><span class="fg-b grow" data-on="2-" data-hl="2"><!-- 채움: 잎 --></span></li>
            </ul>
          </li>
          <li><span class="fg-b grow" data-on="1-"><!-- 채움: 가지 2 --></span></li>
        </ul>
      </li>
    </ul>
  </div>
  <ol class="cap">
    <li data-on="1"><!-- 채움 --></li>
    <li data-on="2"><!-- 채움 --></li>
  </ol>
  <div class="fig-ctrl"></div>
</figure>
```

- 깊이는 4겹까지 둔다. 폰 폭에서도 줄지 않는 긴 이름은 줄여 쓴다.

## 생키 (`sankey`)

- 언제 쓰나: 양이 갈라지거나 모이는 흐름을 보일 때(요청 100개 중 캐시 적중 · DB 조회 · 실패 비율).
- 쓰지 않을 때: 양이 상관없으면 `flowchart`를 쓴다. 숫자는 출처가 있는 것만 쓰고, 예시 숫자면 그림 제목에 「예시 숫자」를 붙인다.

```html
<figure class="fig" id="fig-sankey" data-kind="sankey" data-steps="2">
  <figcaption class="fig-title"><b><!-- 채움: 이름 --></b> · <!-- 채움: 하는 일 --></figcaption>
  <div class="fig-body">
    <div class="fg-sankey">
      <svg viewBox="0 0 600 220" role="img" aria-label="채움: 흐름 한 줄">
        <!-- 띠: stroke-width 가 양. 두 끝의 y 는 노드 사각형 안에 둔다 -->
        <path class="fg-band grow" data-on="1-" d="M110 70 C300 70 300 50 490 50" stroke-width="60"/>
        <path class="fg-band grow" data-on="2-" data-bad="2" d="M110 140 C300 140 300 170 490 170" stroke-width="30"/>
        <rect class="fg-snode" x="10" y="30" width="100" height="140" rx="8"/>
        <rect class="fg-snode" x="490" y="15" width="100" height="70" rx="8"/>
        <rect class="fg-snode" x="490" y="150" width="100" height="40" rx="8"/>
        <text x="60" y="100" text-anchor="middle"><!-- 채움: 들어옴 --></text>
        <text x="540" y="55" text-anchor="middle"><!-- 채움: 갈래 1 --></text>
        <text x="540" y="175" text-anchor="middle"><!-- 채움: 갈래 2 --></text>
        <text class="fg-k" x="300" y="40" text-anchor="middle"><!-- 채움: 양 --></text>
        <text class="fg-k" x="300" y="200" text-anchor="middle"><!-- 채움: 양 --></text>
      </svg>
    </div>
  </div>
  <ol class="cap">
    <li data-on="1"><!-- 채움 --></li>
    <li data-on="2"><!-- 채움 --></li>
  </ol>
  <div class="fig-ctrl"></div>
</figure>
```

- 노드 사각형을 띠 뒤에 그려서 띠 끝이 사각형 밑으로 숨게 한다(위 조각처럼 `path`를 먼저, `rect`를 나중에 둔다).

## 실물 단계 그림 (`trace`)

- 언제 쓰나: 코드가 한 줄 진행할 때 값이 어느 실제 영역으로 옮겨 가는지 보일 때. 흐름이 중요한 원리는 비유 없이 이 그림으로 그대로 보인다(예: 이벤트 루프의 Call Stack · Web API · Microtask Queue · Task Queue). 학습용은 큰 그림 칸 · 개념 층 · 원리 층에 하나씩 꼭 둔다(콜백 그림은 이 셈에 들지 않는다). 응용 층은 꼭 두지 않는다. 정본은 하네스 레포 ADR-059 결정 1 · 2다.
- 쓰지 않을 때: 영역 상자가 하나뿐이거나 값이 움직이지 않으면 `flowchart` · `code`를 쓴다.
- 꼴: 한 카드 안에 왼쪽 줄 패널(`.code` 안 `.ln`)과 오른쪽 영역 상자 묶음(`.tr-zones`)을 둔다. 지금 줄은 `data-hl`로 단계마다 켠다.
- 영역 상자는 `.tr-zone[data-zone="<실제 이름>"]`이고, 머리 글 `.tr-zone-k`에 같은 이름을 쓴다. 이름은 코드 · 문서에 나오는 실제 이름이다(예: `useQuery 캐시` · `서버` · `Call Stack`). 상자는 2개 이상이다.
- 상자 안 값 조각은 `.tr-tok`이고 `data-on` 범위로 단계마다 켠다. 배역표 개체면 같은 `data-cast`를 단다.
- 값이 옮겨 가면 같은 글의 조각을 두 상자에 서로 다른 범위로 둔다(앞 상자 `data-on="1-2"`, 뒤 상자 `data-on="3-"`).
- 코드가 없는 대상(설계 문서 · 개념)은 `.ln` 한 줄에 동작 하나인 순서 줄을 쓴다.
- 런타임 순서 줄: 마지막 코드 줄 뒤에도 런타임이 값을 옮기면 `.ln` 순서 줄을 코드 줄 뒤에 잇는다. `data-n`은 코드 줄에 이어 매긴다. 줄마다 단계 하나를 켠다. 글은 「<움직이는 쪽>: <동작>」으로 쓴다(예: 「이벤트 루프: Microtask Queue를 다 비운다」). 되풀이되는 흐름이면 마지막 줄에 몇 번 줄로 돌아가는지 쓴다. `.code-k`에 코드 줄과 런타임 줄의 범위를 적는다. 코드가 끝나면 값도 멈추는 대상에는 순서 줄을 더하지 않는다.
- 상자 자리: 상자는 문서에 쓴 차례로 위에서 아래로 쌓인다. 정석이 상자를 옆으로도 놓으면 `.tr-zones`에 `style="grid-template-columns: repeat(2, minmax(0, 1fr))"`를 단다. 이때 상자는 왼쪽 위부터 가로로 놓인다(예: 이벤트 루프는 Call Stack · Web API · Microtask Queue · Task Queue 차례).
- 단계는 2개 이상이다. 단계마다 그 단계에 켜지는 줄(`data-hl` 범위가 그 단계를 덮는 `.ln`)이 하나 이상이다.
- 상자 이름이 비거나 머리 글과 다르면 · 상자가 하나뿐이면 · 켜지는 줄이 없는 단계가 있으면 · 켜지는 값 조각이 없으면 검사(`trace` 갈래)에 걸린다.

렌더 뒤 점검(`learn_shot.py`가 낸 그림을 보고):

1. 코드 패널과 영역 상자가 겹치나?
2. 값 조각이 상자 밖으로 나가거나 잘리나?
3. 단계 k에 켜진 줄과 그 단계에 움직인 값이 맞나? 줄이 하는 일과 값이 간 상자가 다르면 고친다.

```html
<figure class="fig" id="fig-principle-trace" data-kind="trace" data-steps="3">
  <figcaption class="fig-title"><b><!-- 채움: 이름 --></b> · <!-- 채움: 하는 일 --></figcaption>
  <div class="fig-body split">
    <div class="code" aria-label="코드">
      <p class="code-k"><!-- 채움: 파일 · 줄 범위 --></p>
      <span class="ln" data-n="1" data-hl="1"><span class="t"><!-- 채움: 코드 한 줄(이스케이프) --></span></span>
      <span class="ln" data-n="2" data-hl="2"><span class="t"><!-- 채움 --></span></span>
      <span class="ln" data-n="3" data-hl="3"><span class="t"><!-- 채움 --></span></span>
    </div>
    <div class="tr-zones">
      <div class="tr-zone" data-zone="채움: 실제 이름"><p class="tr-zone-k">채움: 실제 이름</p>
        <span class="tr-tok grow" data-on="1-2" data-cast="1"><!-- 채움: 값 --></span></div>
      <div class="tr-zone" data-zone="채움: 실제 이름"><p class="tr-zone-k">채움: 실제 이름</p>
        <span class="tr-tok grow" data-on="3-" data-cast="1"><!-- 채움: 옮겨 간 같은 값 --></span></div>
    </div>
  </div>
  <ol class="cap">
    <li data-on="1"><!-- 채움: 1단계 한 문장 --></li>
    <li data-on="2"><!-- 채움 --></li>
    <li data-on="3"><!-- 채움 --></li>
  </ol>
  <div class="fig-ctrl"></div>
</figure>
```

## 비유 그림 (`analogy`)

- 비유는 선택이다. 아래 기준 넷을 모두 넘을 때만 둔다(하네스 레포 ADR-059 결정 4).
  1. 실제 이름으로 영역 상자 · 화살표를 먼저 그려 본다. 그려지면 실물 단계 그림만 두고 비유는 두지 않는다.
  2. 안 그려지는 이유가 셋 중 하나다: 크기 감각(숫자 차이가 커서 감이 안 옴, `data-why="scale"`) · 보이지 않는 성질(그릴 부품이 없는 성질 · 트레이드오프, `data-why="invisible"`) · 사용자 요청(`data-why="asked"`). 셋 밖이면 두지 않는다.
  3. 깨지는 곳 한 줄이 큰 그림 핵심 목록의 한 항목과 반대되면 버린다. 비유가 핵심 동작에서 깨진다는 뜻이다.
  4. 같은 장에서 이 비유가 돕는 실물 단계 그림 뒤에 둔다. 그 그림 id를 `data-for`에 쓴다. 비유는 실물 그림을 대신하지 않는다.
- 검사는 이유 표시(`data-why`가 셋 중 하나) · 짝(`data-for`가 앞에 있는 `trace` 그림)만 센다. 1 · 3은 뜻 판정이라 아래 「6. 다 그린 뒤 점검」의 저장 전 점검과 사람이 볼 것으로 둔다.
- 쓰지 않을 때: 실제 이름만으로 그려지는 흐름이면 `trace` · `flowchart` · `swimlane`을 쓴다. 비유를 글 단락(`p.analogy`)으로 쓰지 않는다. 주간 복습 꼴에는 비유 그림을 쓰지 않는다.
- 이 그림에는 고정 틀이 없다. 아래 조각은 겉(카드 · 장면 자리 · 단계 글 · 다리)만 준다. 장면 속은 개념마다 새로 그린다. 틀을 주면 주제가 바뀌어도 그림이 같아 보인다(0.66 학습용 4장이 모두 얼굴 줄 + 말풍선이었다).

### 1. 장면 고르기

먼저 단계마다 장면에서 바뀌는 것 하나를 정한다. 그다음 차례대로 답한다.

1. 이 개념의 핵심 동작은 무엇인가? 동사 하나로 쓴다. 예: 사본이 낡는다 · 길을 묻는다 · 줄을 선다 · 열쇠를 맞춘다 · 한 자리를 둘이 다툰다.
2. 그 동작을 매일 하는 장소 하나는 어디인가? 장소는 하나만 고른다. 12살이 가 본 곳이어야 한다.
3. 개념의 부분마다 그 장소의 사물 하나가 맞는가(1:1)? 맞는 사물이 없는 부분이 있으면 장소를 바꾼다. 사물이 남으면 그리지 않는다.

### 2. 개념 구조를 공간으로 옮기기

배치는 개념의 구조에서 나온다. 구조가 다르면 배치도 다르다.

| 개념 구조 | 장면 배치 |
|---|---|
| 차례 · 시간 | 왼쪽에서 오른쪽으로 가는 길 · 줄 |
| 거리 · 느림 | 그림 속 실제 거리(가까운 것은 크게 · 앞에, 먼 것은 작게 · 뒤에) |
| 층 · 포함 | 안에 든 그림(건물 단면 속 방, 서랍 속 상자) |
| 위아래 · 맡김 | 세로로 쌓은 층(층계 · 선반) |
| 양 · 몫 | 사물의 크기 · 개수(빈 자리와 찬 자리) |
| 다툼 · 기다림 | 좁은 자리 하나와 그 앞에 모인 사물 |
| 낡음 · 고장 | 사물 위 표시(지난 날짜 · 꺼진 불 · 찢어진 종이 · ✗) |
| 되풀이 · 주기 | 원 · 시계 · 바퀴 |

예(이 견본들을 복사하지 않는다):

- 인덱스: 도서관 단면. 책장 수백 칸이 뒤에 작게, 앞에 색인 카드 서랍 하나가 크게 있다. 「거리 · 느림」과 「층 · 포함」이다.
- 교착 상태: 외나무다리 위에서 마주 선 수레 둘. 다리 양 끝에 각자 잡은 밧줄. 「다툼 · 기다림」이다.
- 커넥션 풀: 렌터카 영업소 주차장 칸 열 개 중 아홉이 비었다가 찬다. 「양 · 몫」이다.

### 3. 그리기

- 장면은 인라인 SVG `svg.fg-scene` 하나다. `viewBox`는 넓게 잡는다(기본 `0 0 640 320`).
- 사물 하나는 `g.fg-prop` 하나다. `data-real`에 실제 이름을 쓴다. 배역표 개체면 같은 `data-cast`를 단다. 사물은 2개 이상이다.
- 사물은 기본 도형(`rect` · `circle` · `ellipse` · `polygon` · `path`) 3~8개로 그린다. 사물마다 알아볼 특징 하나를 꼭 넣는다. 예: 우체통은 투입구, 시계는 바늘, 가게는 차양, 서랍은 손잡이.
- 사물 자리는 좌표로 잡거나, `transform`은 안쪽 `g`에 단다. 단계를 다는 `g`(`data-on`)에는 `transform`을 달지 않는다.
- 장소를 알리는 바닥 · 벽 · 길도 그린다. 사물만 떠 있으면 장소가 안 보인다.
- 장면 안 글자는 비유 이름과 값(가격 · 번호 · 시각)만 짧게 쓴다. 실제 이름은 다리에 쓴다.
- 칠은 클래스로만 고른다. 색 값을 쓰지 않는다.

| 클래스 | 칠 |
|---|---|
| `.ink` | 선만(바탕 없음) |
| `.paper` | 바탕 칠 + 진한 선 |
| `.soft` | 옅은 칠 + 흐린 선 |
| `.cast` | 배역 색 칠(가장 가까운 `data-cast`) |
| `.hot` | 강조 칠(지금 보는 것) |
| `.bad` · `.ok` | 고장 · 맞음 칠 |
| `text` · `text.sub` | 장면 글 · 작은 값 글 |

### 4. 단계 · 다리 · 핵심 한 줄

- 장면은 하나를 끝까지 유지한다. 단계마다 장면 속 무엇이 바뀐다(값이 바뀜 · 사물이 움직임 · 표시가 생김). 바뀌는 `g`에 `data-on` · `data-hl` · `data-bad`를 단다.
- 말은 단계 글(`.cap li`)에 한 단계 한 문장으로 쓴다. 말풍선을 그리지 않는다.
- 단계 글은 비유 문장만 쓴다. 12살 단락을 조각으로 다시 싣던 줄(하네스 레포 ADR-057)은 하네스 레포 ADR-059가 지웠다.
- 다리(`ul.fg-bridge`)는 장면 바로 아래, 그림 카드 안에 둔다. 사물마다 한 줄이다: `<b>비유 이름</b><code>실제 이름 · 코드</code>`. 사물의 `data-real` 글자를 다리에 그대로 쓴다. 다리는 마지막 단계에 켠다(`data-on="<마지막 단계>-"`).
- 깨지는 곳(`p.fg-limit`)은 다리 바로 뒤, 그림 카드 안에 한 문장으로 둔다: 「<비유 사물>은 …지만, <실제 이름>은 …」. 비유가 실제와 다른 곳이다. 마지막 단계에 켠다(`data-on="<마지막 단계>-"`). 머리표 「여기서 다르다」는 CSS가 붙인다. 없거나 비면 검사에 걸린다.
- 비유 없는 핵심 한 줄(`p.core-line`)은 그림 카드 밖 바로 아래에 둔다.

### 5. 하지 말 것

- 얼굴 줄 + 말풍선(옛 틀 `.fg-char` · `.fg-face` · `.fg-say`). 검사에 걸린다.
- 상자 + 화살표 한 줄. 그건 `flowchart`다.
- 같은 HTML의 앞 장면을 복사해 이름만 바꾸기. 장면 뼈대가 같으면 검사에 걸린다. 다시 부르려면 콜백(`data-callback`)으로 부른다.
- 층 비유에 큰 그림 장면의 장소 · 배치를 다시 쓰기. 층 비유는 그 층에서 처음 나오는 어려운 개념 하나를 새 장소로 그린다.
- 외부 이미지 · 이모지 그림 · 아이콘 폰트.

### 6. 다 그린 뒤 점검

그리고 나서 머릿속 점검(저장 전):

1. 실제 이름 상자로 다시 그려 봤나? 그려지면 비유를 지우고 실물 단계 그림만 둔다.
2. 깨지는 곳 한 줄이 큰 그림 핵심 목록의 어느 항목과 반대되나? 반대되는 항목이 있으면 비유를 버린다.
3. 장면 글자를 다 가려도 어떤 장소인지 알아보는가? 아니면 알아볼 특징을 더한다.
4. 이 장면에 다른 개념 이름을 붙여도 말이 되는가? 되면 옮겨 쓸 틀이다. 배치를 개념 구조에 맞춰 다시 그린다.
5. 같은 HTML의 다른 비유 장면과 장소 · 배치가 다른가? 배치는 큰 사물 둘(장면에서 가장 크게 그린 둘)의 자리를 한 줄로 적어 견준다(예: 「왼쪽 건물 · 오른쪽 바깥 집」). 자리는 왼쪽 · 오른쪽 · 위 · 아래 · 안 · 밖으로 적는다. 장소 · 사물 이름이 달라도 두 자리가 같으면 배치가 같은 것이다. 다시 그린다.

렌더 뒤 점검(`learn_shot.py`가 낸 그림을 보고):

1. 글자가 선 · 다른 글자 · 사물과 겹치나?
2. 사물 · 글자가 장면 밖으로 잘리나?
3. 글자를 가려도 어떤 장소인지 알아보나?
4. 같은 HTML의 다른 비유 장면과 비슷해 보이나? 그림에서 머릿속 점검 5의 자리 한 줄을 다시 적어 견준다. 두 자리가 같으면 비슷한 것이다.
5. 단계 k 장면이 단계 글 k를 그리나?

```html
<figure class="fig" id="fig-concept-analogy" data-kind="analogy" data-why="invisible" data-for="fig-concept-trace" data-steps="3">
  <figcaption class="fig-title"><b><!-- 채움: 장면 이름 --></b> · <!-- 채움: 무엇을 닮았나 --></figcaption>
  <svg class="fg-scene" viewBox="0 0 640 320" role="img" aria-label="채움: 장면 한 줄">
    <!-- 채움: 장소(바닥 · 벽 · 길)와 사물. 사물마다 아래 꼴 하나. 도형 · 배치는 이 개념으로 새로 정한다 -->
    <g class="fg-prop" data-real="채움: 실제 이름" data-cast="1"><!-- 채움: 사물 도형 3~8개 --></g>
  </svg>
  <ol class="cap">
    <li data-on="1"><!-- 채움: 비유 문장 한 문장 --></li>
    <li data-on="2"><!-- 채움: 비유 문장 한 문장 --></li>
    <li data-on="3"><!-- 채움: 비유 문장 한 문장 --></li>
  </ol>
  <ul class="fg-bridge" data-on="3-">
    <li data-cast="1"><b><!-- 채움: 비유 이름 --></b><code><!-- 채움: data-real 과 같은 실제 이름 --></code></li>
  </ul>
  <p class="fg-limit" data-on="3-"><!-- 채움: <비유 사물>은 …지만, <실제 이름>은 … 한 문장 --></p>
  <div class="fig-ctrl"></div>
</figure>
```

- 단계가 하나면 `data-steps` · `.cap li`의 `data-on` · 다리의 `data-on` · `p.fg-limit`의 `data-on` · `.fig-ctrl`을 뺀다.

## 격자 (`grid`)

- 언제 쓰나: 이름 붙은 줄 · 열로 맞음 · 틀림을 가를 때(조건마다 되나 안 되나, 요청마다 어느 칸이 바뀌나).
- 쓰지 않을 때: 줄이 데이터 꼬임을 보이는 표면 코드 패널 옆 표 줄(`.mdt`, `data-kind="code"` 카드 안)로 둔다. 기준이 둘이고 칸이 넷이면 `matrix`를 쓴다.

```html
<figure class="fig" id="fig-grid" data-kind="grid" data-steps="2">
  <figcaption class="fig-title"><b><!-- 채움: 이름 --></b> · <!-- 채움: 하는 일 --></figcaption>
  <div class="fig-body">
    <div class="mdt" style="--tpl: minmax(0, 1.2fr) repeat(2, minmax(0, 1fr))">
      <div class="mdt-row"><span class="c h"></span><span class="c h"><!-- 채움: 열 이름 1 --></span><span class="c h"><!-- 채움: 열 이름 2 --></span></div>
      <div class="mdt-row" data-cast="1" data-hl="1"><span class="c"><b class="who" data-cast="1"><!-- 채움: 줄 이름 --></b></span><span class="c fg-yes">✓ <!-- 채움 --></span><span class="c fg-no">✗ <!-- 채움 --></span></div>
      <div class="mdt-row grow" data-cast="2" data-on="2-" data-hl="2"><span class="c"><b class="who" data-cast="2"><!-- 채움: 줄 이름 --></b></span><span class="c fg-yes">✓ <!-- 채움 --></span><span class="c fg-yes">✓ <!-- 채움 --></span></div>
    </div>
  </div>
  <ol class="cap">
    <li data-on="1"><!-- 채움 --></li>
    <li data-on="2"><!-- 채움 --></li>
  </ol>
  <div class="fig-ctrl"></div>
</figure>
```

- 칸은 색만으로 가르지 않는다. ✓ · ✗ 글자를 칸 안에 같이 쓴다.
- 지금 보는 줄은 `.mdt-row`에 `data-hl`을 단다(켜지면 `is-hl`).

## 띠 (`stack`)

- 언제 쓰나: 전체 하나를 몫으로 나눈 비율을 보일 때(요청 시간 중 기다림 몫, 스레드 풀 중 쓰는 몫).
- 쓰지 않을 때: 양이 갈라졌다 모이는 흐름이면 `sankey`, 시간 축 위 겹침이면 `gantt`를 쓴다.

```html
<figure class="fig" id="fig-stack" data-kind="stack" data-steps="2">
  <figcaption class="fig-title"><b><!-- 채움: 이름 --></b> · <!-- 채움: 하는 일 --></figcaption>
  <div class="fig-body">
    <div class="fg-stack">
      <div class="fg-stack-row"><span class="fg-stack-k"><!-- 채움: 줄 이름 --></span><div class="fg-stack-bar">
        <span class="fg-seg" data-cast="1" style="--w: 70"><!-- 채움: 이름 70% --></span><span class="fg-seg" data-cast="2" style="--w: 30"><!-- 채움: 이름 30% --></span>
      </div></div>
      <div class="fg-stack-row grow" data-on="2-"><span class="fg-stack-k"><!-- 채움: 줄 이름 --></span><div class="fg-stack-bar">
        <span class="fg-seg" data-cast="1" style="--w: 40"><!-- 채움 --></span><span class="fg-seg is-hl" data-cast="2" style="--w: 60"><!-- 채움 --></span>
      </div></div>
    </div>
  </div>
  <ol class="cap">
    <li data-on="1"><!-- 채움 --></li>
    <li data-on="2"><!-- 채움 --></li>
  </ol>
  <div class="fig-ctrl"></div>
</figure>
```

- 띠(`.fg-stack-bar`) 하나 안 칸들의 `--w` 합은 100이어야 한다. 합이 100이 아니면 검사에 걸린다.
- `--w`에는 단위 없이 숫자만 쓴다(`--w: 60`). 단위를 붙이면(`60%`) 칸이 접히고 검사에 걸린다. 칸 글의 「70%」 같은 표시는 칸 안 글이라 그대로 둔다.
- 칸 글에 이름과 몫을 같이 쓴다. 칸이 좁아 글이 잘리면 줄 이름 칸이나 단계 글에 쓴다.
- 숫자에 출처가 없으면 그림 제목에 「예시 숫자」를 붙인다.

## 두 축 (`axes`)

- 언제 쓰나: 이름 붙은 두 축(예: 동시 요청 수 × 응답 시간) 위에서 무엇이 어디서 어디로 옮겨 가는지 보일 때.
- 쓰지 않을 때: 칸 넷으로 가르기만 하면 `matrix`, 시간 축 하나 위 겹침이면 `gantt`를 쓴다.

```html
<figure class="fig" id="fig-axes" data-kind="axes" data-steps="2">
  <figcaption class="fig-title"><b><!-- 채움: 이름 --></b> · <!-- 채움: 하는 일 --></figcaption>
  <div class="fig-body">
    <div class="fg-axes">
      <svg viewBox="0 0 600 260" role="img" aria-label="채움: 그림 한 줄">
        <path class="fg-axis" d="M60 20 V220 H580"/>
        <text class="fg-ax-k" x="60" y="12" text-anchor="middle"><!-- 채움: 세로 축 이름 --></text>
        <text class="fg-ax-k" x="580" y="244" text-anchor="end"><!-- 채움: 가로 축 이름 --></text>
        <g class="fg-arrow grow" data-cast="1" data-on="1-"><path d="M110 190 L290 120"/><path d="M276 118 L290 120 L282 132"/></g>
        <g class="fg-arrow grow" data-cast="2" data-on="2-" data-hl="2"><path d="M290 120 L500 60"/><path d="M486 58 L500 60 L490 72"/></g>
        <circle class="fg-pt" data-cast="1" cx="110" cy="190" r="6"/>
        <text x="110" y="212" text-anchor="middle"><!-- 채움: 시작 자리 이름 --></text>
        <text x="500" y="48" text-anchor="middle"><!-- 채움: 끝 자리 이름 --></text>
      </svg>
    </div>
  </div>
  <ol class="cap">
    <li data-on="1"><!-- 채움 --></li>
    <li data-on="2"><!-- 채움 --></li>
  </ol>
  <div class="fig-ctrl"></div>
</figure>
```

- 화살표 하나는 `g.fg-arrow` 하나다. 몸통 `path`와 머리 `path`를 같이 넣는다. 단계는 `g`의 `data-on` · `data-hl`로 켠다.
- 축 이름은 늘 쓴다. 눈금 숫자에 출처가 없으면 그림 제목에 「예시 숫자」를 붙인다.

## 콜백 (앞 그림 다시 부르기)

앞 그림을 같은 배치로 다시 불러, 바뀐 점만 단계로 켜는 카드다. 학습용은 원리 · 응용 층마다 하나 이상 둔다(앞 층 그림 · 표지 증상 그림). 층 첫 장의 목적지 앵커 조각과 종합 앞 회수 장도 같은 꼴이다(`data-callback="fig-anchor"`). 회수 장의 단계 수는 SKILL 「목적지와 회수」를 따른다.

1. 앞 그림 카드를 통째로 복사한다.
2. id만 새로 짓고, `figure`에 `data-callback="<앞 그림 id>"`를 단다. 앞 그림은 문서에서 이 카드보다 앞에 있어야 한다.
3. 배치 · 상자 순서 · 상자 글 · 배역 색은 그대로 둔다. 바뀌지 않은 상자에서는 `data-on` · `.grow`를 뗀다(처음부터 보인다).
4. 바뀐 상자 하나만 단계로 켠다.
   - 상자를 바꾸면: 같은 자리에 `.alt` 상자 둘을 둔다. 옛 상자는 `data-on="1"`, 새 상자는 `data-on="2-"`와 `.grow`다.
   - 상자를 더하면: 끝에 `.grow` 상자를 `data-on="2-"`로 더한다.
5. 단계 글 1은 「앞에서 본 그림이다」, 단계 글 2는 바뀐 상자 하나만 짚는다.

```html
<figure class="fig" id="fig-principle-callback" data-kind="flowchart" data-callback="fig-concept" data-steps="2">
  <figcaption class="fig-title"><b><!-- 채움: 앞 그림 이름 --></b> · <!-- 채움: 이 층에서 바뀐 점 --></figcaption>
  <div class="fig-body">
    <div class="flow">
      <div class="node" data-cast="1"><span class="node-k"><!-- 채움: 앞 그림 그대로 --></span><b><!-- 채움 --></b></div>
      <svg class="arr" viewBox="0 0 36 16" aria-hidden="true"><path d="M2 8h29M25 2l7 6-7 6"/></svg>
      <div class="node alt" data-on="1"><span class="node-k"><!-- 채움: 앞 그림 그대로 --></span><b><!-- 채움 --></b></div>
      <div class="node alt grow" data-on="2-" data-cast="2"><span class="node-k"><!-- 채움: 바뀐 상자 --></span><b><!-- 채움 --></b></div>
    </div>
  </div>
  <ol class="cap">
    <li data-on="1"><!-- 채움: 앞에서 본 그림이다 --></li>
    <li data-on="2"><!-- 채움: 바뀐 상자 하나만 짚는다 --></li>
  </ol>
  <div class="fig-ctrl"></div>
</figure>
```

- 그림 제목 앞에 「↩ 앞 그림 다시 · 」가 저절로 붙는다. 제목에 다시 쓰지 않는다.
- 전체 보기 · 인쇄 · JS 꺼진 보기에서는 `.alt` 상자 둘(옛 상자 · 새 상자)이 나란히 같이 보인다. 다른 `.alt`와 같은 동작이다.
