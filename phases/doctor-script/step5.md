# Step 5: doctor-html

`P/`는 `plugins/claude-harness/`다.

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/doctor-2026-12-25/PRD.md: 「무엇을」 · 「상황별 동작」의 화면 줄 · 「수용 조건」의 AC-18 · AC-19
- docs/plans/doctor-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-9 · 「상세 설계」의 「점검 결과 화면」
- docs/plans/doctor-2026-12-25/DESIGN-DOC.md: 「10. 상세 설계」의 화면 그림 하나만 본다. 배치의 정본이다
- P/skills/harness-doctor/scripts/doctor.py(step 4까지의 결과)
- 옛 견본의 색과 막대: `git show origin/main:plugins/claude-harness/skills/harness-score/assets/template.html`에서 `:root`의 색 변수와 막대 모양만 본다

## 의도

- 채우는 수용 조건: AC-18 · AC-19
- `tdd: false`: 이 레포에는 새 테스트를 쓰지 않는다(ADR-072)

## 작업

- 새 파일 `P/skills/harness-doctor/scripts/doctor_html.py`: `render(repo_name, date, rows, first, counts, score) -> str`. 파일을 쓰지 않는다
  - 위에서부터 레포 이름과 날짜 · 먼저 고칠 것 · 점수와 앞 점수(날짜, 떨어짐 · 그대로 · 오름. 없으면 「견줄 점수 없음」) · 표시별 개수 · 검사별 결과(🔴 → ⚠️ → 확인 못 함 → ✅ → 알림 → 해당 없음) · 점수 칸 일곱의 막대다
  - 먼저 고칠 것은 화면을 열자마자 보이게 가장 크게 둔다. 무엇 · 자리 · 고치는 법이 있다. 없으면 「없음」이고, 확인 못 한 검사가 있으면 그 수를 같이 적는다
  - 2번 검사의 「판정 안 한 글자 N개」가 접지 않은 자리에 보인다
  - `detail`이 있는 줄은 `<details>`로 접는다
  - 레포에서 온 글자는 모두 `html.escape`를 거친다. 바깥 글꼴 · 스크립트 · 그림을 부르지 않는다. 좁은 화면에서도 가로로 넘치지 않는다. 표시는 색과 글자를 같이 쓴다
- `doctor.py`: 결과 목록 하나로 대화의 줄과 화면을 만든다. 셈과 먼저 고칠 것을 두 번 구하지 않는다
  - 자리: 레포의 `.claude/reports/harness-doctor.html`. 쓰기 전에 `git check-ignore`로 제외됐는지 본다. 아니거나 git 레포가 아니면 레포 밖 임시 폴더에 쓴다
  - 그 자리나 `.claude/reports`가 심볼릭 링크면 레포 밖 임시 폴더에 쓴다
  - 출력의 마지막 줄은 `화면: <절대 경로>`다. 못 쓰면 `화면: 못 만듦: <까닭>`이고 종료 코드는 바뀌지 않는다
  - 「하네스 없음」이면 화면을 만들지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`)
- 화면의 셈 · 먼저 고칠 것 · 점수 · 검사별 줄이 표준 출력과 같다
- 결과 폴더가 제외된 레포와 아닌 레포 모두 돌린 뒤 `git status --short`에 새 줄이 없다
- 규칙 글에 `<script>`를 적은 임시 레포에서도 그 글자가 태그로 들어가지 않는다

## 검증 절차

1. 검증 세션이 임시 레포 셋(문제 있음 · 없음 · 제외 안 됨)에서 돌리고, 브라우저로 화면을 연다
2. 결과는 검증 세션이 `phases/doctor-script/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 금지
- 결과 화면 말고는 파일을 쓰지 않는다. 날짜 폴더를 만들지 않는다
- `~/.claude` 아래(대화 기록 · 설정)를 읽지 않는다. 스킬이 시키는 플러그인 글은 예외다
