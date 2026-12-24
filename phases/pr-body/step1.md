# Step 1: body-template-order-and-fold

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pr-body-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1, AC-2, AC-11, AC-13, AC-14 · 「결정」의 절 순서 · 접을 절 · 접는 꼴 · 안 고친 리뷰 지적 자리 · 레포 밖 고칠 것 자리 · 바뀐 규칙 줄 절
- docs/plans/pr-body-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-2, R-3, R-4, R-5, R-6, R-7 · 「코드 지도」의 `body-template.md` 행 · 「상세 설계」
- plugins/claude-harness/skills/pr-write/references/body-template.md (고칠 파일. 통째로 읽는다)

## 의도

- 채우는 수용 조건: AC-1, AC-2, AC-11, AC-13(본문 틀 쪽), AC-14(본문 틀 쪽) — `pr-write`가 쓰는 PR 글의 틀에서 「사람이 볼 것」을 Summary 바로 아래로 올리고 확인 기록 다섯 절을 접는다

## 작업

고칠 파일은 `plugins/claude-harness/skills/pr-write/references/body-template.md` 하나다. tdd: false — 사유: 이 레포에는 테스트가 없다(하네스 레포 ADR-072).

1. 5줄의 순서 문장을 새 순서로 고친다. 새 순서: `Summary → 사람이 볼 것 → 「전 → 후」 → 바뀌지 않은 것 → 위험 → Risk Score → 변경 사항 → 스크린샷(UI 변경일 때, 4.8단계) → 스키마 변경 확인(스키마 변경일 때, 4.95단계) → 못 본 것 → 배포 뒤 볼 것 → 관련 이슈 → 확인 기록`. 이어서 「확인 기록 아래에는 변경 유형 · 결정 기록 · 모델이 검증한 것 · 리뷰 결과 · 회고(SDD일 때)를 이 차례로 접어 둔다. 글은 지우지 않는다」를 적는다. 그 줄의 나머지 문장(「PR 성격에 따라 …」 · 「큰 PR은 …」)은 그대로 둔다
2. 코드 블록 안의 절을 위 순서로 옮긴다. 절의 본문 글(주석 · 표 · 목록)은 옮기기만 하고 고치지 않는다. 아래 3~6에서 말한 줄만 더한다
3. 접는 다섯 절(변경 유형 · 결정 기록 · 모델이 검증한 것 · 리뷰 결과 · 회고)은 `## 관련 이슈` 절 뒤에 `## 확인 기록` 제목을 두고 그 아래에 이 차례로 둔다. 절마다 아래 꼴로 바꾼다. 그 절의 `##` 제목 줄은 지우고 같은 글자를 `<summary>`에 쓴다(회고는 `회고 (SDD로 진행했을 때)`). `<summary>` 줄 뒤와 `</details>` 줄 앞의 빈 줄을 빼지 않는다

   ```markdown
   <details>
   <summary>결정 기록</summary>

   (그 절의 본문 그대로)

   </details>
   ```

   `## 확인 기록` 제목 바로 아래에 주석 한 줄을 둔다: `<!-- 에이전트가 확인한 기록이다. 절마다 접어 둔다. 글은 지우지 않는다. <summary> 줄 뒤와 </details> 줄 앞의 빈 줄을 빼면 표와 목록이 깨진다. 이 제목을 지우면 가드가 앞 절의 목록을 더 센다 -->`
4. 「사람이 볼 것」 절의 주석 끝에 안 고친 리뷰 지적 줄을 쓰는 법을 더한다. 아래 조건이 모두 글에 있어야 한다
   - 안 고친 리뷰 지적은 이 절 끝에 목록이 아닌 맨 글로 쓴다(`- `로 시작하면 가드가 남은 항목으로 센다)
   - 🟡 이상과 「확인 필요」는 지적마다 한 줄이다. 꼴: `안 고친 리뷰 지적: <번호> <등급> <한 줄> — <안 고친 이유>`
   - 🟢는 개수만 쓴다. 꼴: `안 고친 🟢 지적 N개`
   - 남은 지적이 없으면 줄을 두지 않는다
   - 볼 것이 「없음」일 때도 「없음」 아래에 둔다
   - 지적의 자세한 글은 아래 접힌 「리뷰 결과」에 있다고 한 구절 적는다
   - 공개 레포의 안 고친 보안 지적은 「리뷰 결과」 주석대로 개수만 쓴다
5. 「변경 사항」 절의 주석에 바뀐 규칙 줄 절을 쓰는 법을 더한다. 아래 조건이 모두 글에 있어야 한다
   - 규칙 글의 바뀐 줄을 통째로 실으면 그 절은 「변경 사항」 뒤 제자리에서 접는다(`## 확인 기록` 아래가 아니다)
   - 접힌 줄의 이름은 `바뀐 규칙 줄 (파일 N개)`다. N은 바뀐 규칙 파일 수다
   - 바뀐 줄은 코드 블록(```` ```diff ````)에 넣는다. 코드 블록 없이 넣으면 그 안의 글자가 규칙 후보로 읽힌다
   - 싣지 않는 PR에는 이 절을 두지 않는다
6. 접힌 회고의 주석에 한 줄을 더한다: 근거 층이 전역 지침 · 메모리인 지적은 이 접힌 회고 안에 `### 레포 밖 고칠 것` 제목으로 싣는다. 회고 안의 하위 제목(`###`)은 `<summary>`로 바꾸지 않는다(규칙 후보를 읽는 스크립트가 제목 줄을 읽는다)
7. 3줄(「레포에 `.github/PULL_REQUEST_TEMPLATE.md`가 없을 때 이 구조로 쓴다」)과 「전 → 후」 · 「바뀌지 않은 것」 · 「위험」 · Risk Score 절의 글은 고치지 않는다

고정할 규칙(ARCHITECTURE 「불변 규칙」)

- 「사람이 볼 것」은 `## 사람이 볼 것` 제목 그대로 둔다. `<summary>`로 바꾸지 않는다(R-2)
- `## ⚠️ Risk Score:` 머리 줄은 틀에 하나만 둔다(R-6)
- 사람이 볼 카드의 꼴을 이 파일에 옮겨 적지 않는다. 지금처럼 `human-card.md`를 가리킨다(R-7)

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과 — 검증 세션이 판정한다
- 검증 세션이 틀의 `## ` 제목 줄과 `<summary>` 줄을 차례로 뽑아 AC-1의 순서와 견준다: `grep -nE '^(## |<summary>)' plugins/claude-harness/skills/pr-write/references/body-template.md`
- 검증 세션이 step 시작 커밋의 틀과 고친 틀에서 절마다 본문 줄을 뽑아 견준다. 고친 틀에 없는 옛 줄은 접은 다섯 절의 `##` 제목 줄과 5줄의 순서 문장뿐이다(AC-2)
- `grep -c '^## ⚠️ Risk Score' plugins/claude-harness/skills/pr-write/references/body-template.md`가 1이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/plans/pr-body-2026-12-25/ARCHITECTURE.md`의 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/pr-body/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 금지: `plugins/claude-harness/hooks/lib/pr_merge_ok.py` · `plugins/claude-harness/skills/conductor/scripts/merge_checks.py` · `.claude/harness.json` · 버전 파일을 고치지 않는다. 레포 글에 사람 이름과 개인 컴퓨터의 실제 경로를 쓰지 않는다
