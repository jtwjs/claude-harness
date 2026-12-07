# Step 5: review-fix

## 읽어야 할 파일

- docs/tv4-2026-12-07/ADR.md (ADR-047 D1 · D3 · D4)
- plugins/claude-harness/skills/tutorial/SKILL.md · references/arch-map.md · assets/tutorial-template.html
- `phases/tv4/index.json`의 `reviews` 1회차 `issues`(이 step이 고칠 목록)

## 의도

- 채우는 수용 조건: AC-5 · AC-10 — step 4 실제 환경에서 새 맥락 에이전트가 스킬 글만 보고 만들다 걸린 곳 중 이번 트랙이 쓴 글의 빈칸 · 모순만 고친다. 같은 레포를 v4와 같은 꼴로 다시 만들게 한다

## 작업

세 파일만 고친다. 고칠 자리마다 한 문장 안팎이다. 다른 글은 바꾸지 않는다.

1. `references/arch-map.md` 띠 표 「외부」 행: 「이 레포 코드가 아닌 것」이 「코드가 도는 곳으로 가른다」와 부딪친다(브라우저에서 도는 npm 엔진을 외부에 놓게 됨). 외부 행을 「네트워크 너머에서 도는 것(DB · 큐 · 스토리지 · 외부 API · 다른 팀 서비스)」으로 바꾸고, 표 아래 「도는 곳은 코드에서 찾는다」 문단 앞에 한 문장을 더한다: 「레포가 import해 같은 곳에서 도는 패키지(엔진 · SDK)는 레포 코드가 아니어도 그 도는 곳 띠에 둔다.」
2. `SKILL.md` 「장 꼴」 4번: 첫머리를 「안쪽 동작(큰 그림 장은 두지 않는다)」으로 바꾼다. 틀과 견본 v4 모두 2장에는 안쪽 동작 화면이 없다
3. 「4줄」의 뜻: `SKILL.md` 「장 꼴」 4번의 「오른쪽 글이 4줄을 넘으면」을 「오른쪽 목록이 4항목을 넘으면」으로, 틀 179줄 채움 주석의 같은 구절도 같게 바꾼다. 틀의 채움 주석 「4줄 이하」 셋(267 · 396 · 468줄 부근)은 「4항목 이하」로 바꾼다
4. `SKILL.md` 「틀과 저장」 1번 「장 칸은 장 수만큼 더하거나 뺀다.」 뒤에 한 문장: 「더한 장은 장 칸 id(`ch-N`)와 그 안 그림 id(`fig-trace-N` 처럼)에 장 번호를 붙여 겹치지 않게 한다.」
5. `SKILL.md` 「보고 형식」: 「잡은 대상 · 시작 커밋 · 렌즈 한 줄」을 「잡은 대상 · 시작 커밋 · 렌즈 · 받은 제품 재료 수 한 줄」로 바꾼다(「대상 잡기」 6번과 맞춤)
6. `SKILL.md` 「Why(1장)」 주요 기능 표 문장: 「표 아래에 「짝은 폴더 이름으로 한 추정」을 쓴다」를 「폴더 이름으로 짝지은 행이 있으면 표 아래에 그 기능 이름과 「짝은 폴더 이름으로 한 추정」을 쓴다」로 바꾼다

## Acceptance Criteria

- 타입 검사 · 빌드: 이 레포 `verify`에 없음
- `verify.$step.test` 통과(`bash hooks/test.sh --since {since}`) — 검증 세션이 판정한다
- 아래 `S=plugins/claude-harness/skills/tutorial/SKILL.md` · `A=plugins/claude-harness/skills/tutorial/references/arch-map.md` · `T=plugins/claude-harness/skills/tutorial/assets/tutorial-template.html`
- 1: `grep -c '이 레포 코드가 아닌 것' $A` 가 0 · `grep -c '네트워크 너머' $A` 가 1 · `grep -c '그 도는 곳 띠에 둔다' $A` 가 1
- 2: `grep -c '큰 그림 장은 두지 않는다' $S` 가 1
- 3: `grep -c '4줄' $S $T` 가 모두 0 · `grep -c '4항목' $S` ≥ 1 · `grep -c '4항목' $T` ≥ 4
- 4: `grep -c 'fig-trace-N' $S` 가 1
- 5: `grep -c '받은 제품 재료 수 한 줄' $S` 가 1
- 6: `grep -c '폴더 이름으로 짝지은 행이 있으면' $S` 가 1
- 옛 꼴이 돌아오지 않음: `grep -cE '3~5|장 끝 화면|지도로 돌아가기|체크' $S` 가 0 · `grep -cE 'type="checkbox"|cp-btn' $T` 가 0
- 범위: `git diff --name-only <step 5 시작 sha>` 가 이 세 파일뿐(상태 파일 제외)
- tdd: false 이유: 스킬 글 · 틀 주석 문장만 바뀐다. 「필요한 테스트」 (가)~(바)에 드는 동작이 없다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/tv4/index.json`의 step 5에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 실제 서비스 · 회사 이름을 글에 넣지 않는다(공개 레포).
- 이 step만의 멈춤 조건: 위 여섯 자리 밖을 고쳐야 하면 고치지 않고 검증 세션에 이유를 보내고 멈춘다.
