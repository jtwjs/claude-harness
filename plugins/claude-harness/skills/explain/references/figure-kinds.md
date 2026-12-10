# 그림 종류 고르기와 조각

이 파일은 학습용 그림 카드에 넣을 그림 종류를 고르는 규칙과 종류마다 복사할 HTML 조각을 담는다. 다른 스킬(튜토리얼)도 이 조각을 쓸 수 있다. 카드 꼴 · 색 · 단계 엔진 · 부품 모양의 정본은 `references/learn-look.md`다. 둘이 다르면 그 파일이 맞다.

## 고르는 규칙

- 층(답하는 자리)마다 아래 여덟 종류 중 하나 이상을 그린다.
- HTML 한 장 전체에서 서로 다른 종류를 3개 이상 쓴다. 같은 종류만 되풀이하지 않는다.
- `code`(코드 패널) · `map`(지도 그림)은 셈에 들지 않는다. 써도 되지만 여덟 종류를 대신하지 않는다.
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
| `code` | 코드 패널 | 안 든다 |
| `map` | 지도 그림 | 안 든다 |

조각 공통:

- 상자는 `.fg-b`다. 작은 머리 글은 `.fg-k`다. 상자에 `.grow` · `data-on` · `data-hl` · `data-bad` · `.ok`를 그대로 단다. 고장 자리는 `.xb[data-bad]`를 상자 안에 둔다.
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
