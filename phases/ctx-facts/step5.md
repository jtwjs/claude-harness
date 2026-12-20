# Step 5: compare-fixes

## 읽어야 할 파일

- plugins/claude-harness/skills/conductor/references/dispatch.md
- plugins/claude-harness/skills/conductor/references/session-end.md
- plugins/claude-harness/templates/.claude/references/track-brief.md
- plugins/claude-harness/templates/.claude/references/tracks.md (55행만)
- plugins/claude-harness/skills/sdd/references/design.md

## 의도

- 새 맥락 에이전트가 옛 글과 새 글을 견줘 찾은 것 가운데, 회사 자료나 노트 원문이 공개 레포로 나갈 수 있는 것 둘과 실제로 돌릴 때 틀리는 것 셋을 고친다

## 작업

1. 회사 자료 표시. 지금은 트랙이 어느 사실이 회사 자료인지 모른다
   - `dispatch.md` 「싣기 전에 본다」의 회사 자료 줄과 `track-brief.md` 사실 절의 주석: 회사 자료에서 온 사실은 글 끝에 `(회사 자료)`를 붙인다
   - `design.md` 13행과 「맥락」 줄: `(회사 자료)`가 붙은 사실은 공개 레포에 번호만 쓴다
   - `design.md`의 「사람이 볼 것」 줄: `(회사 자료)`가 붙은 사실은 공개 레포에서 고르지 않는다. 이 표는 PRD로 복사된다
2. 글자 그대로 실은 예 표시. 지금은 트랙이 일반화한 글로 알고 설계서에 옮길 수 있다
   - `dispatch.md` 「옮기기」와 `track-brief.md` 주석: 실제 예 한 줄 앞에 `(글자 그대로)`를 붙인다
   - `design.md` 13행: `(글자 그대로)`가 붙은 예는 레포에 옮기지 않고, 번호와 꼴을 풀어 쓴 한 구절만 쓴다. 검사식은 옮겨도 된다. `(회사 자료)`도 붙었으면 검사식도 옮기지 않는다
3. 「씀」을 대조하는 자리. 지금은 구현 결정에만 쓰인 사실이 늘 「모름」이 된다
   - `track-brief.md` 「실은 사실」: 설계서 「4. 고른 안과 버린 안」의 「이유」 칸에 번호가 없는 「씀」은, 그 줄 아래에 어느 결정에 썼는지 번호마다 한 줄로 적는다. 썼는데 사실이 틀렸으면 「틀림」으로 적는다. PR이 여럿이면 마지막 보고의 줄은 작업 전체의 쓰임이다
   - `session-end.md`: 대조할 자리를 「4. 고른 안과 버린 안」의 「이유」 칸으로 적는다. 거기 없으면 보고에 적힌 결정 한 줄을 본다. 둘 다 없을 때만 「모름」이다. 「맥락」과 「9. 열린 질문」에 있는 번호는 쓰임으로 세지 않는다
4. 레포 사본에서 옮기는 줄. 지금 글대로면 손대지 않은 옛 사본에서도 옛 사실 칸과 옛 보고 순서가 되살아난다(재현함)
   - `dispatch.md`와 `tracks.md` 55행: 레포가 일부러 더한 줄만 옮긴다. 플러그인 틀에 같은 칸이나 같은 절이 있으면 플러그인 틀의 글을 쓴다. 애매하면 플러그인 틀을 쓴다
5. 레포 ADR 자리. 첫 칸의 먼저 볼 자리에 레포 ADR이 있는데 에이전트에게 레포 경로를 주지 않는다
   - `dispatch.md` 「주는 것」에 대상 레포의 ADR 폴더 경로를 더한다. 없으면 「없음」

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 실패 0
- 바꾼 파일은 위 다섯뿐이고 `tracks.md`는 한 줄만 바뀐다
- `ledger.md`의 세는 명령은 바꾸지 않는다. 장부 줄의 꼴 `실은 사실: 1 씀 · 2 안 씀`이 그대로다
- `(회사 자료)`와 `(글자 그대로)`가 주는 쪽(dispatch · track-brief)과 받는 쪽(design)에 글자까지 같게 있다

## 금지사항

- step 1과 같다. `tdd: false`(ADR-072)
- 위에 없는 글은 고치지 않는다. 더 보이면 끝 메시지에 적는다
