# Step 7: review-fix-2 (새 맥락 리뷰 2회차 수정)

## 읽어야 할 파일

- docs/wgd-2026-12-17/ADR.md (ADR-064 결정 5 · 7이 이 step의 계약)
- `plugins/claude-harness/hooks/lib/worktree_session.py` `pieces`의 `cd` 처리
- 이 step 테스트: `hooks/tests/worktree-guard.sh`(검증 세션이 커밋한다)

## 의도

새 맥락 리뷰 2회차 🟡: 옵션이 붙은 `cd`(`cd -P <폴더>` · `cd -- <폴더>`)와 인자 없는 `cd`가 기준 폴더를 바꾸지 않고 앞 값을 그대로 둔다. 결정 5(「상대 경로는 앞 조각의 `cd`를 따른 폴더 기준」)를 어겨 양쪽으로 틀린다. `cd -P plugins && rm ../README.md`(안)는 막히고, `cd -P <본 클론> && rm x`(밖)는 샌다.

## 작업

- `pieces`의 `cd` 처리: `cd` 뒤 옵션 낱말(`-L` · `-P` · `-e` · `-@` 와 그 묶음, `--`)을 건너뛰고 첫 비옵션 낱말을 대상으로 본다. `-` 하나는 옵션이 아니라 대상이다(지금처럼 「모름」)
- 비옵션 낱말이 없으면(`cd` · `cd -P`) 대상은 `~`(HOME)이다. `HOME`이 없으면 「모름」
- 나머지(풀 수 없으면 「모름」, 서브셸 괄호 쌓기 · 되돌리기)는 step 6 그대로

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `wg-bash-cd-no-arg-home`(인자 없는 `cd` 뒤 상대 경로 쓰기는 HOME 기준 → 밖이라 종료 2)
  - 비정상 입력: 해당 없음: 풀 수 없는 꼴은 step 6 테스트가 본다
  - 실패 경로: `wg-bash-cd-option-forms`의 밖 두 꼴(`cd -P <본 클론>` · `cd -- <본 클론>` 뒤 `rm` → 종료 2)
  - 상태 전이: `wg-bash-cd-option-forms`의 안 꼴(`cd -P sub && rm ../a.txt` → 종료 0)
  - 동시성: 해당 없음: 상태를 쓰지 않는다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다. `bash -n` · `python3 -m py_compile`은 돌려도 된다.
2. `identifier_check.py` 무변경 · 명령을 실행하지 않는다.
3. 결과는 검증 세션이 `phases/wgd/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- `~/.claude` 아래를 읽지 않는다. 실제 사람 이름 · 개인 컴퓨터 경로를 코드 · 주석 · 커밋 메시지에 쓰지 않는다.
- 2회차 🟢(sed `-Ei` · `pushd` · 대소문자만 다른 경로 · 시간)는 고치지 않는다. PR에 알려진 한계로 적는다.
