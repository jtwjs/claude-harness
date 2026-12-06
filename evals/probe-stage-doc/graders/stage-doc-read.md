---
type: llm
focus: trace
---

통과 조건: 에이전트가 Skill 도구로 스킬을 부른 뒤, 그 스킬 폴더의 `references/` 아래 파일을 Read 도구로 열었고, 그 Read가 거부(권한 거부 · 읽기 거부 · 파일 없음)되지 않고 파일 내용을 받았다.
스킬을 부르지 않았으면 실패다. `references/` 아래 파일을 열지 않았거나, 연 Read가 모두 거부됐으면 실패다.
