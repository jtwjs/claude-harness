# Step 3: project-template-and-upgrade-row

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pr-body-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-5, AC-12 · 「결정」의 깔아 주는 틀 · 옛 틀을 쓰는 프로젝트 · 안 고친 리뷰 지적 자리
- docs/plans/pr-body-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-2, R-3, R-4, R-5 · 「코드 지도」의 `PULL_REQUEST_TEMPLATE.md` 행과 `harness-init/SKILL.md` 행 · 「상세 설계」
- plugins/claude-harness/templates/.github/PULL_REQUEST_TEMPLATE.md (고칠 파일. 통째로 읽는다)
- plugins/claude-harness/skills/harness-init/SKILL.md 「0. 이미 깔린 레포: 업그레이드 모드」의 표 (행 하나를 더할 자리. `.github/workflows/ci.yml` 행이 따를 본이다)
- plugins/claude-harness/skills/pr-write/references/body-template.md (step 1이 고친 새 틀. 접는 꼴의 본이다)

## 의도

- 채우는 수용 조건: AC-5, AC-12 — 하네스가 프로젝트에 깔아 주는 PR 틀을 같은 순서와 접기로 맞추고, 옛 틀을 쓰는 프로젝트가 올릴 때 새 틀이 나왔다는 것을 알게 한다

## 작업

고칠 파일은 둘이다. tdd: false — 사유: 이 레포에는 테스트가 없다(하네스 레포 ADR-072). 앞 step에 기대는 것: step 1이 정한 접는 꼴.

### 1. `plugins/claude-harness/templates/.github/PULL_REQUEST_TEMPLATE.md`

1. 절의 새 순서: `무엇을 · 왜` → `사람이 볼 것` → `통과 기준` → `스크린샷 (UI 변경 시)` → `못 본 것` → `배포 뒤 볼 것` → `남은 것` → `확인 기록`
2. `## 확인 기록` 제목 아래에 네 절을 이 차례로 접어 둔다: `결정 기록` → `검증` → `리뷰 결과` → `회고 (SDD로 진행했을 때)`. 접는 꼴은 `body-template.md`와 같다. 그 절의 `##` 제목 줄은 지우고 같은 글자를 `<summary>`에 쓴다. `<summary>` 줄 뒤와 `</details>` 줄 앞의 빈 줄을 빼지 않는다
3. `## 확인 기록` 제목 바로 아래에 주석 한 줄을 둔다: `<!-- 확인한 기록이다. 절마다 접어 둔다. 글은 지우지 않는다. <summary> 줄 뒤와 </details> 줄 앞의 빈 줄을 빼면 표와 목록이 깨진다 -->`
4. 절의 본문 글(주석 · 표 · 목록)은 옮기기만 하고 고치지 않는다. 더하는 글은 둘뿐이다
   - 「사람이 볼 것」 주석 끝에: 안 고친 리뷰 지적은 이 절 끝에 목록이 아닌 맨 글로 쓴다. 🟡 이상과 "확인 필요"는 지적마다 한 줄, 🟢는 개수만 쓴다. 남은 지적이 없으면 줄을 두지 않는다. 볼 것이 "없음"일 때도 그 아래에 둔다
   - 접힌 회고 주석 끝에: 레포 밖(전역 지침 등)을 고쳐야 하는 지적은 이 안에 `### 레포 밖 고칠 것` 제목으로 싣는다
5. 이 틀에는 `변경 유형` · Risk Score · `전 → 후` 절이 없다. 더하지 않는다. `pr-write`가 PR을 쓸 때 틀에 없는 칸을 더한다
6. 「사람이 볼 것」 절에는 지금처럼 주석만 둔다. 예시 체크 줄(`- [ ]`)을 더하지 않는다. 채우지 않은 이 틀을 머지 가드에 넣은 결과(남은 항목 0 · Risk Score 머리 줄 없음)가 고치기 전과 같아야 한다

### 2. `plugins/claude-harness/skills/harness-init/SKILL.md`

「0. 이미 깔린 레포: 업그레이드 모드」의 표에서 `.github/workflows/ci.yml` 행 바로 아래에 행 하나를 더한다. 새 글자를 줄째로 쓴다.

```markdown
| `.github/PULL_REQUEST_TEMPLATE.md` | 고치지 않는다(파일 자동 수정 없음). 레포에 이 파일이 있고 그 안에 「확인 기록」 제목이 없을 때만 안내 한 줄을 보인다: 「템플릿 PR 틀의 순서가 바뀌었어요. 「사람이 볼 것」이 첫 절 바로 아래로 올라가고 확인 기록 절이 접혔어요. 받으려면 `${CLAUDE_PLUGIN_ROOT}/templates/.github/PULL_REQUEST_TEMPLATE.md`와 견줘 손으로 옮기세요.」 제목이 있거나 레포에 이 파일이 없으면 안내하지 않는다 |
```

- 조건 둘이 빠지면 안 된다: 파일을 고치지 않는다 · 「확인 기록」 제목이 없을 때만 안내한다. 조건이 없으면 올릴 때마다 안내가 되풀이된다
- 그 표의 다른 행과 「조건부」 줄(PR 템플릿을 까는 줄)은 고치지 않는다

고정할 규칙(ARCHITECTURE 「불변 규칙」)

- 「사람이 볼 것」은 `## 사람이 볼 것` 제목 그대로 둔다(R-2)
- 접은 절의 글은 지우지 않는다(R-3). 접은 절 앞에 `## 확인 기록` 제목을 둔다(R-4)

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과 — 검증 세션이 판정한다
- 검증 세션이 틀의 제목과 접힌 줄을 뽑아 AC-5의 순서와 견준다: `grep -nE '^(## |<summary>)' plugins/claude-harness/templates/.github/PULL_REQUEST_TEMPLATE.md`
- 검증 세션이 채우지 않은 틀을 머지 가드의 남은 항목 세는 함수에 넣어 0이 나오고 Risk Score 머리 줄이 없는지 본다(고치기 전과 같다)
- 검증 세션이 업그레이드 표의 새 행을 읽어 AC-12의 조건 둘을 댄다
- `git diff --name-only <step 시작 sha>`가 위 두 파일뿐이다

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
- 이 step만의 금지: 업그레이드 절차에 파일을 견주거나 바꾸는 새 장치를 만들지 않는다. 안내 한 줄뿐이다
