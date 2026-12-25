# Step 4: drop-size-limit

`P/`는 `plugins/claude-harness/`다.

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/doctor-2026-12-25/PRD.md: 「무엇을」
- P/scripts/rule_index.py의 `SIZE_LIMIT` · `SIZE_EXEMPT` · `f["size"]`를 쓰는 자리
- P/templates/stacks/README.md의 규칙 층 줄과 「나누기」 줄 · P/skills/harness-init/SKILL.md 「장부」의 「크기」 줄 · P/skills/harness-doctor/SKILL.md의 검사 표 · docs/design-notes.md 2 · 3절

## 의도

- 규칙과 장부의 파일 하나에 거는 크기 상한을 없앤다(사용자, 2026-12-25). 근거 없이 들어온 숫자였다. 다른 숫자로 바꾸지 않는다
- 맡는 수용 조건은 없다. 설계서를 확정한 뒤 사용자가 더한 일이다
- `tdd: false`: 이 레포에는 새 테스트를 쓰지 않는다(ADR-072)

## 작업

아래 글자를 그대로 쓴다. 적지 않은 문장은 그대로 둔다.

1. `P/scripts/rule_index.py`: `SIZE_LIMIT` · `SIZE_EXEMPT` · 「본문 크기」 알림을 지운다. `f["size"]`를 다른 데서 쓰지 않으면 그 값을 만드는 줄도 지운다. 머리 글의 「크기는 머리를 빼고 센다. 머리는 모델에 실리기 전에 떼어진다.」 줄과 뒤의 빈 줄 하나도 지운다. 다른 알림과 종료 코드는 그대로다
2. `P/templates/stacks/README.md`
   - 지금: 「어느 층이든 `rules/*.md`는 전부 `paths:` 필수이고 본문은 파일당 4KB(4,096바이트)까지다. 넘으면 설명부터 `references/`로 내린다.」 → 새: 「어느 층이든 `rules/*.md`는 전부 `paths:` 필수다. 설명은 `references/`에 둔다.」
   - 「나누기:」 줄의 앞부분. 지금: 「백엔드 장부는 처음부터 세 파일이다(묶음이 많아 한 파일이면 ≈4KB를 넘는다). 장마다 `paths:`가 다르고, 넘어도 더 나누지 않고 바이트를 보고한다(하네스 레포 ADR-052 D6). 프론트 장부가 ≈4KB를 넘으면 「테스트와 확인」을」 → 새: 「백엔드 장부는 처음부터 세 파일이다. 장마다 `paths:`가 달라서 만지는 파일에 걸리는 장만 실린다. 기존 레포에 채워 재 보니, 실리는 양은 적는 법을 조여서가 아니라 이렇게 나눠서 줄었다. 더 나누지 않고 바이트를 보고한다(하네스 레포 ADR-052 D6). 프론트 장부는 한 파일로 둔다. 사용자가 나누자고 하면 「테스트와 확인」을」
   - 같은 줄. 지금: 「그래도 넘으면 「서버 데이터와 폼」」 → 새: 「더 나누자고 하면 「서버 데이터와 폼」」
3. `P/skills/harness-init/SKILL.md`의 「9. 크기:」 줄을 통째로 바꾼다. 다른 트랙도 만지는 파일이라 이 줄만 고친다

   ```markdown
   9. 크기: 끝 보고에 장부마다 바이트를 적는다. 크기를 보고 나누지 않는다. 사용자가 나누자고 하면 프론트 장부만 「장부」 절의 나누는 법대로 나눈다(하네스 레포 ADR-052 D6)
   ```

4. `P/skills/harness-doctor/SKILL.md`
   - 검사 13의 칸에서 「 · 파일 하나의 크기」를 뺀다
   - 표 아래 설명 줄을 통째로 바꾼다

     ```markdown
     - `paths:`를 붙이면 늘 실리는 양(5)이 줄 뿐이다. 맞는 파일을 만지면 그 규칙이 통째로 실린다. 그래서 설명은 `references/`로 내린다
     ```

5. `docs/design-notes.md`
   - 「2. 컨텍스트 3층」 표의 `.claude/rules/*.md` 행. 지금: 「파일당 ≈10KB 이하」 → 새: 「상한 없음. 설명은 `references/`에 둔다」
   - 「3. 로드 예산」 첫 줄. 지금: 「`paths:` 없는 rules 합계 ≈10KB · 개별 rules 파일 ≈10KB — `harness-doctor` 검사 5가 잰다.」 → 새: 「`paths:` 없는 rules 합계 ≈10KB — `harness-doctor` 검사 5가 잰다.」

그대로 두는 것: 늘 실리는 규칙의 합계 기준(`doctor.py`의 `ALWAYS_LIMIT` · `cadence-reminder.sh`) · 백엔드 장부 세 파일과 장마다 다른 `paths:` · 읽기 버퍼 4096 · 지난 기록

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`)
- `python3 scripts/hook-scenes.py` 어긋남 0
- `git grep -nE '4 ?KB|SIZE_LIMIT|SIZE_EXEMPT|본문 크기|파일 하나의 크기' -- plugins docs scripts ':!docs/plans'`에 남는 것이 `P/templates/.claude/rules/rule-writing.md`의 두 줄뿐이다. 그 두 줄은 사용자 허락을 받고 다른 step에서 고친다
- 5,000바이트가 넘는 규칙 파일을 넣은 임시 레포에서 `python3 plugins/claude-harness/scripts/rule_index.py check`와 점검 스크립트가 크기 알림을 내지 않는다. 고치기 전 코드는 같은 레포에서 알림을 낸다

## 검증 절차

1. 검증 세션이 위 명령을 돌리고, 임시 레포에서 고치기 전과 뒤의 출력을 견준다
2. 결과는 검증 세션이 `phases/doctor-rules/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 금지
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · 틀의 규칙)과 장부 폴더(`P/templates/stacks/*/ledger/`)를 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다
