# ADR — elq

> 번호는 지휘(`conductor`)가 발급했다: ADR-051(2026-12-10). 원문은 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md)(최종본 9212889)다. 이슈 없음. 줄 번호는 2b6d2a5 기준이다. (← 검증 세션)

## ADR-051 학습용 틀은 공용 style · script 안에 더하기만 하고, 그림 종류는 `fg-` CSS 부품과 참고 문서로 낸다

- 상태: 결정 (2026-12-10). 열린 결정 0 (← 9. 열린 질문과 누가 정하나)
- 맥락: tutorial · request-map은 학습용 틀의 `<style>` 첫 블록과 `<script>`를 그대로 끼워 쓴다(`skills/tutorial/SKILL.md:101`, `skills/request-map/SKILL.md:94`). tutorial 틀은 `two` · `split` · `stack` · `vs` · `trace` · `queue` · `band` · `col` · `l` · `r` · `t` 클래스를 쓴다(`skills/tutorial/assets/tutorial-template.html`). 틀 JS는 요소가 없으면 그 기능만 건너뛴다(`skills/explain/references/learn-look.md:319-326`). 끝 기준은 그림 여덟 종류(플로차트 · 마인드맵 · 스윔레인 · 간트 차트 · 2x2 매트릭스 · 피시본 · 트리 · 생키)를 요구하는데, 지금 부품은 흐름 상자 · 지도 그림 · 표 줄 · 코드 패널뿐이다(`learn-look.md:181-190`) (← 맥락)
- ADR 조건(`plugins/claude-harness/skills/sdd/references/design.md` 「끝」 3번): 되돌리기 비싸다(공용 style · script는 explain · tutorial · request-map 세 스킬과 볼트 주간 학습노트가 같이 쓴다) · 코드만 보면 왜 학습용 전용 동작이 tutorial에도 실리는 script 안에 있는지, 왜 그림 조각이 틀이 아니라 참고 문서에 있는지 모른다 · 버린 방법이 있다 (← 검증 세션)

### 결정할 것

| # | 정할 것 | 선택지 | 추천 | 주체 |
|---|---|---|---|---|
| D1 | 그림 여덟 종류를 내는 방법 | A 틀 첫 `<style>`에 `fg-` 이름 CSS 부품 + 종류마다 HTML 조각과 「언제 쓰나」를 새 참고 문서에 / B 세션이 매번 자유 SVG / C 틀에 여덟 그림을 다 넣고 지우게 함 | A | 트랙(2026-12-10, 지휘 수용) |
| D2 | 새 동작(사전 시험 · 떠올려 쓰기 · 입력칸 · 결과 줄 꼬리)을 넣는 자리 | A 지금 `<script>` 하나 안에, 요소가 있을 때만 도는 꼴로 / B 두 번째 `<script>` | A | 트랙(2026-12-10, 지휘 수용) |

### 결정

1. 그림 부품은 틀 첫 `<style>`에 `fg-`로 시작하는 클래스로 더한다. 종류마다 HTML 조각 · 「언제 쓰나」 · 단계 쓰는 법을 `skills/explain/references/figure-kinds.md` 한 장에 둔다. 그림 카드는 `figure.fig[data-kind]`로 종류를 단다(D1) (← 4. 고른 안과 버린 안)
2. 새 동작은 지금 `<script>` 안에 둔다. 새 요소(`.q[data-pre]` · `.q[data-kind="recall"]` · `.pre-reveal` · `#reflect`)가 없는 문서에서는 아무것도 바꾸지 않는다(D2) (← 4. 고른 안과 버린 안)
3. 공용 부분의 기존 클래스 · id · data 속성 · `LRN` 함수 · 이벤트 이름은 바꾸거나 지우지 않는다. 결과 줄 앞부분(`explain 학습용 결과 · <파일> · <맞은 수>/<문항 수> · 틀림 ...`)도 그대로이고, 끝 입력이 있을 때만 꼬리 ` · 후설명: <글>`이 붙는다 (← 우리 칸)

- 설계 문서 주제: figure-kinds · shared-script-additive (← 4. 고른 안과 버린 안)
- 결정 주체: D1 · D2 트랙(지휘 수용) (← 9. 열린 질문과 누가 정하나)
- 대안(버린 방법):
  - 세션이 매번 자유 SVG(D1). 헤드리스에서 꼴이 들쭉날쭉하다 (← 4. 고른 안과 버린 안)
  - 틀에 여덟 그림을 다 넣기(D1). 틀이 커지고 지우지 않은 빈 그림이 남기 쉽다 (← 4. 고른 안과 버린 안)
  - 두 번째 `<script>`(D2). tutorial 글은 「`<script>`」라고만 해서 둘 다 복사할지 갈리고, tutorial 글은 이 트랙 소유 경로 밖이다 (← 4. 고른 안과 버린 안)
- 결과(트레이드오프):
  - 얻는 것: 그림 꼴이 결과마다 고르다. tutorial · request-map 화면은 그대로이고, 원하면 같은 부품을 바로 쓸 수 있다 (← 5. 트레이드오프)
  - 잃는 것: 첫 `<style>` · `<script>`가 커지고, tutorial · request-map 결과에도 쓰지 않는 CSS · JS가 실린다. 새 부품 이름이 tutorial 클래스와 겹치면 tutorial 화면이 깨지므로 `fg-` 이름을 지켜야 한다 (← 5. 트레이드오프)
