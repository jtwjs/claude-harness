# Step 8: slim-shipped-template-and-pr-write

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/pr-body-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-5, AC-6, AC-12
- docs/plans/pr-body-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-8 · 「상세 설계」의 「깔아 주는 틀의 접힌 기록」 줄
- plugins/claude-harness/templates/.github/PULL_REQUEST_TEMPLATE.md (통째로)
- plugins/claude-harness/skills/pr-write/SKILL.md 의 「5단계」
- plugins/claude-harness/skills/harness-init/SKILL.md 업그레이드 표의 `.github/PULL_REQUEST_TEMPLATE.md` 행

## 의도

- 채우는 수용 조건: AC-5, AC-6, AC-12 — 깔아 주는 PR 틀과 자기 틀이 있는 레포의 규칙, 업그레이드 안내를 step 7의 본문 틀과 같은 기준(위험 칸 없음 · 확인 기록은 줄여 한 번 접음)에 맞춘다

## 작업

고칠 파일은 셋이다. 아래에 적은 곳 말고는 한 글자도 고치지 않는다. tdd: false — 사유: 이 레포에는 테스트가 없다(하네스 레포 ADR-072).

`PULL_REQUEST_TEMPLATE.md`에는 「규칙」과 「후보」를 붙여 쓴 네 글자를 쓰지 않는다. 머지 뒤 점검이 채우지 않은 틀에서 가짜 후보로 읽는다.

### 1. `plugins/claude-harness/templates/.github/PULL_REQUEST_TEMPLATE.md`

`## 확인 기록` 줄은 그대로 둔다. 그 아래 주석부터 파일 끝까지를 아래 글로 바꾼다. 파일은 `</details>` 줄과 줄바꿈 하나로 끝난다.

```markdown
<!-- 확인한 기록을 짧게 쓰고 한 번 접는다. <summary> 줄 뒤와 </details> 줄 앞의 빈 줄을 빼면 작은 제목과 목록이 깨진다. 작은 제목(`###`)은 지우지 않는다 -->

<details>
<summary>확인한 기록</summary>

### 결정 기록

<!-- 결정마다 한 줄: 고른 안 — 이유 (누가). 「누가」는 사용자 · 지휘 · 트랙처럼 역할로 쓴다. 이름과 회사 정보는 쓰지 않는다. 설계 문서가 따로 있으면 결정을 옮기지 않고 그 자리만 적는다. 결정이 없으면 "없음" -->

### 검증

- [ ] `.claude/harness.json`의 `verify` 통과 (실행 출력 확인). 테스트 전체는 PR CI 결과로 본다. CI가 없으면 PR 직전 로컬 전체 1번의 출력
- [ ] `verify.test`가 비어 있다면 → 그 사실을 위 "못 본 것"에 적었다

### 리뷰 결과

<!-- 안 고친 지적마다 한 줄: 번호 등급 한 줄 — 안 고친 이유. 안 고친 지적이 없으면 "안 고친 지적 없음", 리뷰를 안 했으면 "미실행". 공개 레포면 안 고친 보안 지적은 개수만 적는다 -->

### 회고

<!-- SDD로 진행했을 때만 쓴다. 아니면 이 제목을 지운다. 배운 것과 규칙으로 남길 것만 쓴다. 건너뛴 REFLECT 항목은 `REFLECT 건너뜀: <항목> — <이유>` -->
<!-- 레포 밖(전역 지침 등)을 고쳐야 하는 지적은 이 아래에 `#### 레포 밖 고칠 것` 제목으로 싣는다 -->

</details>
```

### 2. `plugins/claude-harness/skills/pr-write/SKILL.md` 5단계

세 문단에서 한 구절씩 바꾼다.

「레포에 `.github/PULL_REQUEST_TEMPLATE.md`가 있으면」으로 시작하는 문단:

- 지금: `「사람이 볼 것」 · 「전 → 후」 · 「바뀌지 않은 것」 · 「위험」 네 칸과 Risk Score 표 가운데`
- 새: `「사람이 볼 것」 · 「전 → 후」 · 「바뀌지 않은 것」 세 칸과 Risk Score 표 가운데`

「본문에 「모델이 검증한 것」」으로 시작하는 문단:

- 지금: `본문에 「모델이 검증한 것」(돌린 명령 · 결과)과`
- 새: `본문에 「모델이 검증한 것」(결과 한 줄)과`

「「리뷰 결과」 · 「못 본 것」 · 「배포 뒤 볼 것」도 고정 칸이다」로 시작하는 문단:

- 지금: `틀에 없는 확인 기록 절(「결정 기록」 · 「모델이 검증한 것」 · 「리뷰 결과」 · 「회고」)은 `## 확인 기록` 제목 아래에 이 차례로 접어 둔다. 틀에 그 제목이 이미 있으면 새 제목을 또 두지 않고 그 아래에 이어서 접는다. 없으면 본문 끝에 제목을 하나 두고 그 아래에 접는다. 접는 꼴은 body-template.md에 있다. 틀에 있는 절은 접지 않는다.`
- 새: `틀에 없는 확인 기록(「결정 기록」 · 「모델이 검증한 것」 · 「리뷰 결과」 · 「회고」)은 `## 확인 기록` 제목 아래에 줄여 쓰고 한 번 접는다. 접힌 글 안에는 이 차례로 작은 제목(`###`)을 둔다. 틀에 그 제목이 이미 있으면 새 제목을 또 두지 않고 그 아래에 이어서 접는다. 없으면 본문 끝에 제목을 하나 두고 그 아래에 접는다. 접는 꼴과 줄이는 법은 body-template.md에 있다. 틀에 있는 절은 접지도 줄이지도 않고 틀이 시킨 대로 채운다.`

### 3. `plugins/claude-harness/skills/harness-init/SKILL.md` 업그레이드 표의 PR 틀 행

안내 글의 한 문장만 바꾼다.

- 지금: `「사람이 볼 것」이 첫 절 바로 아래로 올라가고 확인 기록 절이 접혔어요.`
- 새: `「사람이 볼 것」이 첫 절 바로 아래로 올라가고 확인 기록이 짧아져 한 번 접혀요.`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `verify.test`는 이 레포에 없다(ADR-072). 검증 세션이 채우지 않은 깔아 주는 틀을 머지 가드의 세는 함수에 넣어 본다: 남은 항목 0 · Risk Score 머리 줄 없음 · 후보 0줄(고치기 전과 같다)
- 깔아 주는 틀의 `<details>` 줄은 하나이고 그 안의 `###` 제목이 결정 기록 · 검증 · 리뷰 결과 · 회고 차례다
- `grep -c '「위험」' plugins/claude-harness/skills/pr-write/SKILL.md` 가 0이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `bash scripts/syntax-check.sh`만 돌려도 된다.
2. 결과는 검증 세션이 `phases/pr-body/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(`docs/plans/` · `phases/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 커밋만 하고 push하지 않는다. push는 검증 세션이 한다.
