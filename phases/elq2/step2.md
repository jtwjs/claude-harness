# Step 2: template-and-text

## 읽어야 할 파일

- CLAUDE.md, `docs/elq2-2026-12-10/PRD.md`(범위 ② · ④ · ⑥, AC-4~6), `docs/elq-2026-12-10/ADR.md`(ADR-051: 공용 script는 더하기만, 새 JS는 `run('quiz')` 블록 안, 자기 요소가 없으면 아무것도 안 바꾼다)
- `plugins/claude-harness/skills/explain/assets/learn-template.html`의 복습 칸(`#review`) 주석과 `run('quiz')` 블록(사전 시험 `pre` · `reveal` · `deckView` · `lrn:slide` 듣는 곳), 장 넘기기 블록의 「전체 보기」 단추(토글 뒤 `go(cur, 0)`이 `lrn:slide`를 낸다)
- `plugins/claude-harness/skills/explain/references/learn-look.md` 「문항 칸」 표
- `plugins/claude-harness/skills/explain/SKILL.md` 「## 학습용」 절의 「복습 장」 줄

## 작업

1. 틀 `run('quiz')` 블록: 「전체 보기」로 바뀌어 한 장씩 보는 화면이 아니게 되면, 이미 고른(`pick`이 있는) 사전 시험 중 아직 안 연 것을 모두 `reveal`한다. 고르지 않은 문항은 그대로 둔다. 기존 `lrn:slide` 듣는 곳 안에서 `deckView()`를 보는 식이면 새 이벤트 · 새 이름이 필요 없다. 장 넘기기 블록 · 다른 칸 코드는 고치지 않는다. 지우거나 이름을 바꾸는 줄 없이 더하기만 한다.
2. 틀 복습 칸 주석: 「원본 HTML의 보기 · 정답 · 해설을 그대로 옮기고」에 「떠올려 쓰기 문항이면 보기 없이 떠올려 쓰기 꼴(질문 · 모범 답)로 옮긴다」를 더한다.
3. `learn-look.md` 「문항 칸」 표의 「옮긴 문항(복습)」 줄: 「객관식과 같다」를 「원본 꼴(객관식 또는 떠올려 쓰기)과 같다」로 바꾼다.
4. `SKILL.md` 「복습 장」 줄: `wrong` 목록의 첫 문항은 그 목록 이름의 HTML(짝, `<이름>.wrong(-n).md` → `<이름>.html`)에서 찾는다는 것과, 그 문항이 복습 문항(`data-from`이 있음)이면 짝 HTML에 옮겨 둔 문항을 그대로 쓰고 원본 파일은 열지 않는다는 것을 한 문장으로 더한다. 학습용 절 밖은 고치지 않는다.

## 수용 조건

- 헤드리스 Chrome 검사(검증 세션): 한 장씩 보기에서 사전 시험을 고르고 「전체 보기」로 바꾸면, 그 문항 정답 자리에 판정이 1개 생기고 안내 글이 0개다. 안 고른 문항 정답 자리는 안내 글 1개, 판정 0개다. 다시 한 장씩 보기로 돌아가 정답 장에 가도 판정은 1개다. 콘솔 오류 0개
- 기존 id · class · data 속성 · `LRN` 함수 · `lrn:` 이벤트 중 지운 것 0(기준 커밋과 기계 대조)
- `grep`: SKILL.md 「복습 장」 줄에 「짝」 1번 이상 · learn-look.md에 「객관식과 같다」 0번 · 틀 복습 칸 주석에 「떠올려 쓰기」 1번 이상
- 테스트 그대로 통과(판정 스크립트 둘)

## 하지 말 것

- 테스트 파일 · `learn_path.py`를 고치지 않는다. 테스트를 실행하지 않는다.
- 두 번째 `<script>` · localStorage를 더하지 않는다.
