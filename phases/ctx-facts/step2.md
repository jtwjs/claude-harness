# Step 2: conductor-receive

## 읽어야 할 파일

- docs/plans/ctx-2026-12-20/PLAN.md: 「나머지 글」 표 · 「쓰임을 적는 꼴」
- docs/plans/ctx-2026-12-20/ADR.md: D1 · D6
- step 1이 고친 `track-brief.md`의 「진행 방식」과 「끝나면 지휘에 보고」
- plugins/claude-harness/skills/conductor/의 `SKILL.md` · `references/doorbell.md` · `references/ledger.md` · `references/session-end.md` · `references/seat.md`

## 의도

- 완료 조건 4: 쓰임 한 줄을 장부에 적고 다시 센다. 빠진 트랙은 「모름」이다

## 작업

- `SKILL.md`: 보고 순서를 적은 곳(「상황 → 절」 표의 초인종 행)에 「실은 사실」을 더한다. `allowed-tools`에 `Agent`를 더한다
- `doorbell.md`: 「첫 보고」 행을 더한다(트랙 → 지휘, 사실 번호마다 이해한 바 한 줄씩. 잘못 읽은 것이 있으면 지휘가 바로 고쳐 준다. 맞으면 답하지 않아도 된다). 끝 보고 행의 목록에 「실은 사실」을 더한다
- `ledger.md`
  - 「언제 무엇을 부르나」 표에 행을 더한다: 끝 보고에서 실은 사실의 쓰임을 받았다 → `add 판정 "실은 사실: 1 씀 · 2 안 씀" --track <트랙>`. 없으면 `"실은 사실: 없음"`
  - 짧은 절 「실은 사실 세기」를 만든다. 아래 명령을 두고 `<시작 번호>`는 세기 시작할 트랙 줄의 번호라고 적는다. 줄이 없는 트랙은 「모름」이고, 같은 트랙에 줄이 여럿이면 마지막 줄을 쓴다. 그만둔 트랙도 나오니 빼고 읽는다

    ```bash
    jq -nRr --argjson from <시작 번호> '
      [inputs | fromjson? | objects] as $r
      | [$r[] | select(.["종류"]=="트랙" and .["닫는 줄"]==null and .["번호"]>=$from)] | map(. as $t
        | ([$r[] | select(.["종류"]=="판정" and .["트랙"]==$t["트랙"] and .["번호"]>$t["번호"]
            and ((.["글"]//"")|startswith("실은 사실: ")))] | last | .["글"]) as $g
        | {t:$t["트랙"], g:($g // "모름")})
      | (.[] | "\(.t)  \(.g)"),
        "씀 \([.[].g|scan("[0-9]+ 씀")]|length) · 안 씀 \([.[].g|scan("[0-9]+ 안 씀")]|length) · 틀림 \([.[].g|scan("[0-9]+ 틀림")]|length) · 번호 모름 \([.[].g|scan("[0-9]+ 모름")]|length) · 줄 없는 트랙 \([.[]|select(.g=="모름")]|length)"
    ' ledger.jsonl
    ```

- `session-end.md` 「작업의 끝」: `done`을 부르기 전에 쓰임을 장부에 적는다. 「씀」은 트랙의 말이라, 설계서 결정에 그 번호가 있는지 본다(세트를 지운 PR이면 보고에 적힌 sha에서 읽는다). 없으면 그 번호를 「모름」으로 적는다. 쓰임이 보고에 없으면 적지 않고 이어 간다. 트랙을 멈추거나 다시 묻지 않는다. 「틀림」은 「올릴 것」의 「반대 근거」와 같이 대기 줄로 간다
  - 다른 글이 이 절의 번호(1 · 2 · 3)를 가리키는지 `grep`으로 보고, 번호가 밀리지 않게 1번 안에 넣는다
- `seat.md` 「세 자리 역할」 지휘 행: 「개인 기록 넘기기」에 찾기 에이전트를 띄워 후보를 받고 고르는 것까지 지휘 몫이라고 짧게 더한다(하네스 레포 ADR-081)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 실패 0
- `ledger.md`의 명령을 글에서 그대로 떼어 임시 장부에 돌리면 줄 없는 트랙이 「모름」으로 나온다(검증 세션이 본다)
- 스크립트 파일은 바뀌지 않는다

## 금지사항

- step 1과 같다. 실제 지휘 자리의 장부를 읽거나 쓰지 않는다. `tdd: false`(ADR-072)
