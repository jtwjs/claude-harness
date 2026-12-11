# step 1 — 비유 그림 검사 · 틀 (tdd)

## 의도

AC-1 ~ AC-7. 비유 그림을 고정 틀 대신 장면 + 다리로 검사하고, 틀의 비유 장을 장면 겉으로 바꾼다.

## 수용 조건

- `learn_check.py` `analogy` 갈래:
  - 큰 그림 칸에 비유 그림이 없으면 지금 줄 그대로(「큰 그림 칸에 비유 그림 없음」)
  - 개념(`concept`) · 원리(`principle`) 층마다 콜백(`data-callback`)이 아닌 비유 그림이 하나 이상. 없으면 「<층 id> 층에 비유 그림 없음」
  - 비유 그림마다: 안에 `.fg-char` · `.fg-face` · `.fg-say` 중 하나라도 있으면 「<id> · 옛 틀(얼굴 · 말풍선)」
  - 비유 그림마다(콜백 포함): `svg.fg-scene` 안 `.fg-prop`이 2개 미만이면 「<id> · 사물 N개(2개 이상)」
  - `.fg-prop` 중 `data-real`이 없거나 빈 것이 있으면 「<id> · 실제 이름(data-real) 없는 사물 N개」
  - `ul.fg-bridge`가 없거나, `data-real` 값(공백 정리)이 다리 글(공백 정리)에 없으면 「<id> · 다리(ul.fg-bridge)에 없는 실제 이름 <값>」
  - 콜백이 아닌 비유 그림 둘 이상의 장면 뼈대(`svg.fg-scene` 아래 요소의 (태그, 정렬한 클래스) 차례)가 같으면 「<id1> · <id2> · 장면 뼈대가 같음」. 장면이 없는 그림은 비교하지 않는다
  - 글 비유 단락(`.analogy`) 줄은 그대로
- 틀: 큰 그림 비유 장 · 개념 층 · 원리 층 그림 칸에 비유 그림 장(`h2.slide-claim` + 장면 겉 + `p.core-line`). 장면 속은 주석만. 옛 틀 CSS(`.fg-cast-row` · `.fg-char` · `.fg-face` · `.fg-role` · `.fg-tag` · `.fg-say`)를 지우고 장면 CSS(`.fg-scene` 칠 클래스 · `.fg-bridge`)를 더한다
- 틀을 그대로 넘기면 나온 줄이 모두 `analogy:`이고, 그 밖 갈래는 지난다
- 독스트링 갈래 설명 줄을 고친다

## 엣지 5축

| 축 | 테스트 이름 |
|---|---|
| 정상 | `learn_check_fixture_ok`(견본을 장면 셋으로 바꿈) |
| 경계 | `learn_check_analogy_one_prop_fails`(사물 2개는 통과 · 1개는 걸림) |
| 잘못된 입력 | `learn_check_analogy_face_frame_fails` · `learn_check_analogy_bridge_missing_name_fails` · `learn_check_analogy_layer_missing_fails` |
| 같은 틀 | `learn_check_analogy_same_skeleton_fails`(같은 뼈대 걸림 · 콜백은 통과) |
| 틀 | `learn_check_template_only_analogy`(기존 `learn_check_template_ok` 대체) |

## 테스트

`hooks/tests/explain-learn-check.sh`

## 바꿀 파일

`plugins/claude-harness/skills/explain/scripts/learn_check.py` · `plugins/claude-harness/skills/explain/assets/learn-template.html`
