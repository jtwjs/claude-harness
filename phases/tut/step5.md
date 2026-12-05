# Step 5: review-fixes (code-reviewer 지적 수정)

## 읽어야 할 파일

- plugins/claude-harness/skills/tutorial/assets/tutorial-template.html 의 아키텍처 지도 띠(`class="band grow"` 넷) · 표지 `p.sub`
- plugins/claude-harness/skills/tutorial/SKILL.md 「대상 잡기」 6번 · 「장 꼴」 7 · 8번 · 「지키는 것」
- 계약(읽기만): plugins/claude-harness/skills/explain/assets/learn-template.html:138 `html:not(.deck-all) .grow:not(.is-new) { opacity: .45; }` · plugins/claude-harness/skills/explain/references/learn-look.md 「그림 카드」 `.grow` 줄(새 상자만 밝다)

## 의도

- 채우는 수용 조건: AC-4 · AC-9(그림이 자라며 새 상자만 밝다) · ARCHITECTURE 불변 규칙(외부 요청 0 · 비밀 값 · 홈 경로). 새 맥락 code-reviewer 🟡 3건 + 🟢 3건(같은 파일 한 줄씩)

## 작업

1. 🟡 틀 아키텍처 지도: 띠 `div.band` 넷에서 `grow`를 뺀다(`data-on="1-"`는 남긴다). 부모 `.grow`의 흐림(opacity .45)이 자식 `.tnode.grow`에 곱해져, 2단계에 새로 나온 노드도 흐리게 보인다. 띠마다 주석에 「자라는 단위 하나에만 .grow를 단다(겹치면 흐림이 곱해진다)」를 한 번 적는다
2. 🟡 `SKILL.md` 「지키는 것」 이스케이프 줄을 넓힌다: 대상 레포에서 읽은 글(코드 조각 · 파일 내용 · 커밋 메시지 · 태그 · PR 제목 · 경로 · 이름)은 본문이든 속성(`data-title` 등)이든 `&` · `<` · `>` · `"` · `'`를 HTML 엔티티로 바꿔 넣는다
3. 🟡 홈 경로: `SKILL.md` 「대상 잡기」 6번을 「잡은 경로 · 시작 커밋 · 렌즈를 결과 첫 줄에 쓴다. HTML 머리에는 레포 이름 · 레포 기준 범위 · 시작 커밋 · 렌즈만 쓴다」로 가른다. 「지키는 것」 출처 줄 뒤 「홈 경로 · 사람 이름은 넣지 않는다」를 「HTML 어디에도 절대 경로 · 홈 경로 · 사람 이름은 넣지 않는다」로 넓힌다. 틀 표지 채움 주석은 「레포 기준 범위(레포 전체면 .)」로 맞춘다
4. 🟢 git 명령 범위에 `rev-parse`를 더한다(git 최상위 · git 레포 여부를 알아내는 데 쓴다)
5. 🟢 비밀 값 줄에 비밀번호 · 접속 문자열 · 지난 커밋 diff에 남은 값을 더한다
6. 🟢 `SKILL.md` 「장 꼴」 7 · 8번 순서를 틀과 맞춘다(틀은 장 끝 화면에 체크 단추 → 지도로 돌아가기 → 출처)
- 다른 줄은 바꾸지 않는다

## Acceptance Criteria

- `grep -c 'class="band grow"' …tutorial-template.html` = 0 · `grep -c 'class="band" data-on="1-"' …tutorial-template.html` = 4
- `grep -c '커밋 메시지' plugins/claude-harness/skills/tutorial/SKILL.md` ≥ 1 · `grep -c 'rev-parse' …SKILL.md` ≥ 1 · `grep -c 'HTML 어디에도' …SKILL.md` ≥ 1
- step 2 AC 그대로: 주석 밖 `<script` 0 · `learn-template.html` ≥ 2 · 외부 링크 0 · `#` 색값 0 · back 링크 3 · explain diff 종료 0
- `bash hooks/test.sh --since {since}` 통과 — 검증 세션이 판정한다
- 실제 환경 다시 보기(검증 세션): 아키텍처 지도 2단계에서 새 노드의 조상 opacity 곱이 1이다
- tdd: false — 틀 · 스킬 글

## 금지사항

- hook 우회 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `skills/tutorial/**` 밖을 고쳐야 하면 멈추고 이유를 보낸다.
