# step 5 — review-fix (리뷰 경고 1건)

- tdd: false. 고칠 파일: `plugins/claude-harness/skills/request-map/SKILL.md` 한 파일.
- 출처: 새 맥락 code-reviewer 경고 [35a0c36-1].

## 고칠 것

1. 대상 잡기의 「연결이 설정(compose · `.env` · 문서)에만 있으면」 줄과 「지키는 것」의 「`.env`로 시작하는 파일은 열지 않는다」 줄이 부딪친다. 가리키는 아키텍처 지도 규칙도 `.env`를 설정 근거로 든다.
   - 설정 줄의 괄호에서 `.env`를 뺀다.
   - 그 줄 아래에 한 줄을 더한다: `.env`로 시작하는 파일은 이름과 위치만 적고 연결 증거로 쓰지 않는다. 이 줄은 아키텍처 지도 규칙보다 앞선다.
   - `.env.example` 같은 견본도 지금처럼 열지 않는다(지휘가 넘긴 처리 지시 그대로). 바꾸지 않는다.

## 수용 조건 (F=plugins/claude-harness/skills/request-map/SKILL.md)

- `grep -c 'compose · `.env`' $F` 가 0
- `grep -c '연결 증거로 쓰지 않는다' $F` ≥ 1
- `grep -c '아키텍처 지도 규칙보다 앞선다' $F` ≥ 1
- `grep -c '로 시작하는 파일은 열지 않는다' $F` ≥ 1 (지키는 것 줄 그대로)
- 바뀐 파일은 SKILL.md 하나. 개인 경로 0
