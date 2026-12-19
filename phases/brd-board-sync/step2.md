# Step 2: progress-from-notes

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- docs/plans/brd-2026-12-20/PLAN.md: 「3. 진행 줄」 · 「스스로 정한 것」

## 의도

- 진행 줄이 할 일 노트의 `status`를 따라간다
- `tdd: false` 사유: ADR-072(이 레포에는 테스트가 없고 새 테스트를 쓰지 않는다)

## 작업

파일: `dotfiles/herdr/seat/seat.py` 하나

- `parse_progress(text, note_status=None)`: 입출력 없음을 지킨다. `note_status(제목) -> 표식 | None`을 인자로 받아, 링크가 있는 줄의 상태를 정한다. None이면 ❔다. 인자가 없으면 지금과 똑같이 돈다
- 칸은 머리 글자가 「할 일」로 시작하는 열이다. 그 열이 없으면 모든 줄이 「상태」 칸을 읽는다
- 표 칸 안의 `\|`는 `_table_cells`가 이미 `|`로 바꾼다. `[[제목|보일 글]]` · `[[제목#절]]` · `[[폴더/제목]]`에서 제목만 쓴다
- 값 대응: `✅ done` → ✅ · `🔥 fire` → 🟡 · `🧊 cold` → ⬜ · `💤 pause` → 💤. 앞뒤 공백과 따옴표만 걷고 글자 그대로 견준다
- 링크가 여럿이면 `_group_mark`로 합친다. 단 ❔가 하나라도 있으면 ❔다
- 머리 읽기: 파일 첫 줄이 `---`이고 다음 `---` 앞에 있는 `status:` 줄만 본다
- 찾기: `conductor_conf()`가 `secondBrain.todos`(문자열, 기본 `**`)를 같이 돌려준다. `glob.glob(os.path.join(vault, todos, glob.escape(제목) + ".md"), recursive=True)`. 결과가 정확히 하나일 때만 읽는다. 절대 경로 패턴과 `..`가 든 패턴은 쓰지 않는다
- 기억: 제목 → 경로, 경로 → (`_file_sig`, 표식). 바퀴마다 `_file_sig`만 본다. 노트가 사라지면 그 바퀴에 ❔다. 못 찾은 제목은 30초마다 다시 찾는다. 기억은 `BoardLoop`가 든다
- 노트 하나를 못 읽어도 상태판 바퀴가 오류로 끝나지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- 링크가 없는 표는 화면이 지금과 같다

## 검증 절차

1. 구현 세션은 문법 검사만 돌리고 커밋한다
2. 동작은 검증 세션이 step 5에서 시험 herdr 세션으로 본다. 결과는 검증 세션이 `index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 만들기 금지
- 실제 지휘 자리(seat 워크스페이스) · 실제 상태 폴더 · 지휘 설정 파일을 건드리지 않는다. herdr 명령을 부르지 않는다
- 사람 이름 · 홈 절대 경로 · 실제 할 일 노트 제목을 코드 · 커밋에 쓰지 않는다(공개 레포)
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
