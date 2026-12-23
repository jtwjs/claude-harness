# Step 9: scene-first-not-posted

`tdd: false`(사유: 장면 검사에 장면 하나를 더한다. 이 레포는 테스트를 두지 않는다, ADR-072). 리뷰 1회차의 제안 둘을 받는 수정 step이다.

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/hkf-guard-fixes-2026-12-23/PRD.md: 「수용 조건」의 AC-4
- docs/plans/hkf-guard-fixes-2026-12-23/ARCHITECTURE.md: 「체크마다 기록 확인」
- scripts/hook-scenes.py: 장부 준비(`book` · `row`) · `mrg_not_posted` 준비와 그것을 쓰는 장면 · `last_log`

## 의도

- 채우는 수용 조건: AC-4. 올림 표시는 머리 커밋의 첫 리뷰 줄에서 본다. 지금 장면은 첫 리뷰 줄 하나만 있고 표시가 없는 경우만 본다. 머리 커밋에 표시 없는 첫 리뷰 줄과 표시 있는 검증 줄이 같이 있으면, 판정을 「머리 커밋의 아무 줄에나 표시가 있으면 된다」로 넓힌 코드도 지금 장면을 모두 지난다(리뷰어가 복제본에서 확인). 그 경우의 장면을 하나 둔다

## 작업

1. `scripts/hook-scenes.py`에 장부 준비 하나를 더한다. 장부는 머리 커밋의 첫 리뷰 줄(올림 표시 없음)과 머리 커밋의 검증 줄(올림 표시 있음)이다. `mrg_not_posted` 준비 바로 뒤에 두고, 이름은 그 옆 이름들의 꼴을 따른다
2. 그 준비를 쓰는 장면 하나를 더한다. 꼴은 `mrg_not_posted`를 쓰는 장면과 같고, 기대값도 같다(통과하지 못하고, 이유 글이 올림 표시 없음을 말하고, 훅 기록의 상세 칸이 리뷰 기록 까닭 코드다). 필요한 체크가 검증까지 드는 PR 꼴로 둔다. 그래야 검증 줄이 판정에 실제로 쓰인다
3. `last_log`의 설명 글 「없으면 None」을 「없으면 둘 다 None」으로 고친다
4. 장면 수를 적은 글이 파일 안에 있으면 맞춘다. 플러그인 파일은 고치지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git diff --name-only <넘김 sha>`가 `scripts/hook-scenes.py` 하나다
- `python3 scripts/hook-scenes.py` 종료 0 · 어긋남 0이고 장면 수가 145다. 검증 세션이 돌린다
- 판정기 사본에서 올림 표시를 머리 커밋의 모든 줄에서 보게 바꾸면 새 장면이 어긋난다. 검증 세션이 레포 밖의 새 사본에서 돌린다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. 결과는 검증 세션이 `phases/hkf-guard-fixes/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 금지. 판정기와 위험 명령 훅은 고치지 않는다.
- 변이를 넣어 볼 때는 레포 밖에 새로 만든 폴더의 사본에서만 한다. 작업 폴더의 파일에 변이를 넣지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**`)은 고치지 않는다.
