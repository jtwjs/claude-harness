# Step 3: review-text

리뷰 1회차(새 맥락 code-reviewer, 머리 fcc6d9d)의 🟢 둘을 글로 고친다. 🟢 하나(전체 보기에서 링크로 간 사전 시험 정답 장이 「안 풀었음」으로 잠김, main에도 있음)는 범위 밖이라 PR에 적는다.

## 읽어야 할 파일

- `plugins/claude-harness/skills/explain/SKILL.md` 「## 학습용」 절의 「복습 장」 줄
- `plugins/claude-harness/skills/explain/scripts/learn_path.py` 독스트링의 `review` 설명

## 작업

1. `SKILL.md` 「복습 장」 줄: 둘째 문장 「`wrong` 줄이 있으면 그 목록의 첫 문항을 원본 HTML에서 찾아 옮긴다」의 「원본 HTML」을 「짝 HTML(목록 이름의 HTML)」로 바꾸고, 복습 문항 예외(짝에 옮겨 둔 문항을 그대로 쓰고 `data-from` 파일은 열지 않는다)를 그 문장 바로 뒤로 옮긴다. 다시 옮기는 복습 문항의 `data-from` · `p.src`에는 처음 파일 이름을 그대로 둔다는 구절을 더한다. 문단 끝의 같은 뜻 문장은 지운다(한 번만 말한다). 「복습 장」 줄 밖은 고치지 않는다.
2. `learn_path.py` 독스트링: 「다른 HTML 끼리는 이름 순」을 「다른 HTML 끼리는 짝 HTML 이름 순」으로 고친다. 코드는 고치지 않는다.

## 수용 조건

- `SKILL.md` 「복습 장」 줄에 「원본 HTML에서 찾아」 0번 · 「짝 HTML」 1번 이상 · 「열지 않는다」 1번
- 테스트 그대로 통과(판정 스크립트 둘)

## 하지 말 것

- 테스트 파일 · 틀 · learn-look.md를 고치지 않는다. 테스트를 실행하지 않는다.
