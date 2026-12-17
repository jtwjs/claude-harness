# Step 2: card-format-docs

## 읽어야 할 파일

- CLAUDE.md, docs/lcd-2026-12-17/{PRD,ARCHITECTURE,ADR}.md, docs/lcd-2026-12-17/DESIGN-DOC.md 「8. 상황별 동작」 · 「10. 상세 설계」(카드 꼴 · 보내기 절차 1 ~ 5 · 바꿀 파일 표)
- `plugins/claude-harness/docs/learning-level.md` 전체(지금 개념 카드 꼴)
- `plugins/claude-harness/docs/learning-lists.md` · `plugins/claude-harness/scripts/catalog_card.py`(step 1 결과. 명령 이름 · 종료 코드를 글에 그대로 옮긴다)
- `plugins/claude-harness/skills/sdd/references/ship.md:12` · `plugins/claude-harness/templates/.claude/references/track-brief.md:57,71` · `plugins/claude-harness/skills/conductor/SKILL.md:45` · `plugins/claude-harness/skills/conductor/references/doorbell.md:9,20` · `plugins/claude-harness/skills/conductor/references/seat.md:7-11`
- `plugins/claude-harness/skills/tutorial/SKILL.md:116` · `plugins/claude-harness/skills/request-map/SKILL.md:108` · `plugins/claude-harness/skills/ledger-audit/SKILL.md`(「보고 형식」 줄을 찾는다)
- `plugins/claude-harness/skills/explain/SKILL.md:162-164` — 「기술 카드」 절 이름을 가리킨다. 이 파일은 고치지 않는다

## 의도

- 채우는 수용 조건: AC-5 · AC-7 · AC-8의 글 쪽 — 카드 꼴 · 보내기 절차 · 지휘가 넘기지 않음을 스킬 글이 같은 정본으로 가리키게 한다(ADR-066 결정 1 · 2 · 4 · 5 · 6)

## 작업

- `plugins/claude-harness/docs/learning-level.md`: 카드 전체 꼴의 정본으로 고친다.
  - 머리 주석: 이 문서가 학습 카드(카탈로그 카드) 전체 꼴과 「보내기」의 정본이다. 값 목록은 `learning-lists.md`. 카드를 내는 곳: `sdd` 마무리 · `tutorial` · `request-map` · `ledger-audit`. 「작업 보고에 싣고 레포에 쓰지 않는다」는 그대로
  - 「카드 꼴」 절: DESIGN-DOC 「10. 상세 설계」의 카드 예시와 열쇠 줄 · 작업 요약 · 「내 한 줄」 규칙. `repo` 값은 `gh repo view --json nameWithOwner -q .nameWithOwner` 출력, 안 되면 `git remote get-url origin` 끝 두 마디(`.git` 뺌). `harness`는 `$(claude-harness root)/.claude-plugin/plugin.json`의 `version`. `session`은 `ListAgents` 첫 줄의 자기 이름. `model`은 자기 모델 ID. 작업 요약: `sdd`는 세 줄 요약을 글자 그대로 3줄, 분석 스킬은 결과 첫 줄을 글자 그대로 1 ~ 3줄. 「위와 같음」 · 「위 세 줄」 금지. 「내 한 줄」은 사용자만 채운다
  - 「기술 카드」 절(이름 그대로 둔다): 개념 블록 꼴. 지금 예시의 머리 `[BE] 트랜잭션`을 `name` · `slug` · `tech` · `area` · `keywords` 다섯 줄로 바꾸고, 뜻풀이 줄 이름 「키워드」를 「쉬운 말」로 바꾼다. 나머지 다섯 줄(원래 맥락 · 여기선 왜 · 안 쓰면 · 조심할 것 · 흐름 그림)은 그대로. 상한: 개념 블록 12줄 이하 · 개념 3개 이하(지금 「카드 한 장 8줄 · 전체 25줄」을 바꾼다). 비유 줄 규칙은 그대로
  - 「보내기」 절: DESIGN-DOC 「10. 상세 설계」 보내기 절차 1 ~ 5를 번호 · 명령문으로. 명령은 `python3 "$(claude-harness root)/scripts/catalog_card.py" check <파일>` · `... to`. 설정 칸 이름 `secondBrain.session`만 적고 실제 값은 적지 않는다. 결과 한 줄 글자 「카드 저장소로 보냄」 · 「카드 저장소로 못 보냄: <이유>」 · 「카드 검사 걸림: <출력 첫 줄>」. 지휘 트랙 안에서 분석 스킬을 불렀어도 그 세션이 보내고, 트랙 보고에는 결과 경로 줄만 옮긴다(두 번 보내지 않는다)
- `plugins/claude-harness/skills/sdd/references/ship.md:12`: 학습 카드 줄을 바꾼다 — 꼴은 `learning-level.md`(`source_kind=sdd`), 작업 요약은 세 줄 요약 글자 그대로, 「보내기」대로 보낸 뒤 결과 한 줄과 함께 마무리 보고에 싣는다. 트랙 · 혼자 모두 같다. 「카드 재료는 `explain`」 문장은 그대로
- `plugins/claude-harness/templates/.claude/references/track-brief.md:71` 학습 카드 칸: 「⑤에서 낸 카드와 보낸 결과 한 줄을 그대로 붙인다」로. 57행 순서 문장은 바꾸지 않는다
- `plugins/claude-harness/skills/conductor/SKILL.md:45`: 「학습 카드는 사용자의 개인 기록 자리 … 거기에도 붙이고, 없으면 보고에만 싣는다」를 「카드는 만든 세션이 지식 저장소 세션에 이미 보냈다. 지휘는 보여 주기만 하고 넘기지도 거르지도 않는다」로. 「내 한 줄」 문장은 그대로
- `plugins/claude-harness/skills/conductor/references/doorbell.md:20`: 학습 카드 뒤에 「(트랙이 저장소 세션에 이미 보냄, 지휘는 넘기지 않는다)」를 붙인다
- `plugins/claude-harness/skills/conductor/references/seat.md`: 7행 설정 예시에 `"session": "<지식 저장소 세션 이름>"`을 `secondBrain` 안에 더하고, 10행 아래에 한 줄: `secondBrain.session`은 학습 카드를 받는 세션 이름이다. 지휘만이 아니라 카드를 만드는 아무 세션이 `catalog_card.py to`로 읽는다. 없으면 카드는 보고에만 남는다
- `tutorial` · `request-map` · `ledger-audit` SKILL.md 「보고 형식」 줄에 한 줄씩: 결과 줄 뒤에 학습 카드 한 장(`learning-level.md` 꼴, `source_kind=<스킬 이름>`, `pr=-` · `issue=-`)을 내고 「보내기」대로 보낸다. 그 밖 줄은 고치지 않는다
- 이 step에서는 레포 `CLAUDE.md` · `.claude/rules/**` · `explain/**`을 고치지 않는다
- tdd: false — 바뀌는 것이 글뿐이다. 판정은 기존 `@docs` 묶음(경로 · 크기 검사)과 리뷰가 맡는다

## Acceptance Criteria

- `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다(`@docs` 묶음: `plugin-paths` · `sdd-entry-size` 등)
- `grep -rn "개인 기록 자리" plugins/claude-harness/skills/conductor` 0줄
- `grep -n "쉬운 말" plugins/claude-harness/docs/learning-level.md` 1줄 이상, `grep -n "^\[BE\]" plugins/claude-harness/docs/learning-level.md` 0줄
- `grep -c "learning-level.md" plugins/claude-harness/skills/{tutorial,request-map,ledger-audit}/SKILL.md` 각 1 이상

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. grep은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/lcd-2026-12-17/ARCHITECTURE.md` 불변 규칙(보고 계약 순서 · 「기술 카드」 절 이름 · 실제 설정 값 없음).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/lcd/index.json`의 해당 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 공개 레포: 사람 이름 · 개인 경로 · 지식 저장소의 실제 세션 이름 · 저장소 안 경로를 쓰지 않는다.
