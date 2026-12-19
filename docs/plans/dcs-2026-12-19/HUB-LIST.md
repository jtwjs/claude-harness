# 허브로 넘길 목록 초안

요약은 원문 전체를 읽고 쓴 것이 아니다. 제목과 결정 절(설계서는 「한 줄 요약」과 「고른 안과 버린 안」)을 읽고 썼다. 긴 절은 앞부분만 읽은 것이 있어, 뒤쪽 결정이 빠졌을 수 있다.

요약은 그때 정한 내용이다. 뒤의 결정이 바꾸거나 대신했는지는 적지 않았으므로, 지금 유효한 결정으로 읽지 않는다.

링크는 옛 기록을 지우기 전 커밋에 고정했다. ADR 번호 칸에는 그 파일이 정의한 번호를 적는다. 번호가 없거나 설계서이면 폴더 이름을 적는다. ADR-001~007은 두 파일에 있어 폴더 이름도 같이 적는다.

## ADR 63개

| ADR 번호 | 링크 | 요약 |
|---|---|---|
| ADR-059 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/ana-2026-12-14/ADR.md | 학습용 HTML의 큰 그림 · 개념 · 원리 칸에 실제 이름으로 그린 단계 그림을 꼭 둔다. 비유 그림은 이유 표시와 짝이 되는 실물 그림이 있을 때만 그 뒤에 둔다. |
| ADR-057 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/anl-2026-12-12/ADR.md | 비유 그림의 단계마다 12살 단락을 나눈 조각을 붙이고, 비유가 깨지는 곳을 한 문장 쓴다. 저장 뒤 Aside로 그림을 찍어 점검한다. |
| ADR-073 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/ask-2026-12-19/ADR.md | 트랙 세션의 확인 창은 여는 명령의 설정으로 거절하고, 겹치는 재귀 강제 지우기 패턴을 뺀다. 지우기를 경로로 판정하는 일은 다음 단계로 넘긴다. |
| ADR-052 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/bdl-2026-12-10/ADR.md | 백엔드 규칙을 공통 층과 스택 층으로 나누고, 레포마다 백엔드 장부 세 장을 둔다. 설계 때 건드리는 관점을 고르는 체크리스트 한 장도 둔다. |
| bek-2026-12-10 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/bek-2026-12-10/ADR.md | 백엔드 kit의 계약 · SQL · 유료 호출 입구 규칙 가운데 무엇을 검사로 막고 무엇을 글로만 둘지 정한다. 전체 빌드는 PR CI에서 확인한다. |
| ADR-067 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/cin-2026-12-17/ADR.md | 리뷰 · 디버깅 에이전트는 학습 카드의 재료만 낸다. 카드는 에이전트를 부른 메인 세션이 쓰고 보낸다. |
| ADR-068 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/ckp-2026-12-17/ADR.md | 학습 카드의 개념은 「지식」과 「패턴」 가운데 하나로만 받고 검사가 막는다. 이미 쓴 개념 이름은 스크립트가 카탈로그 머리말에서만 읽는다. |
| ADR-031 · ADR-027 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/design-flow-2026-12-02/ADR.md | 검증 세션이 레포에 설계서를 쓰고 승인 뒤 구현 세션을 연다. 관련 이슈는 묶어 한 트랙이 처리하고, 묶음마다 새 세션을 연다. |
| ADR-022 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/design-phase-2026-11-26/ADR.md | 설계 결정은 지휘를 거쳐 사용자가 하고, 사람은 설계서 한 장만 읽고 고친다. 질문은 서로 기대지 않는 것끼리 라운드로 묻는다. |
| ADR-017 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/design-tools-2026-11-25/ADR.md | 외부 설계 스킬의 개념을 새 스킬 없이 기존 설계 · 계획 절차와 원칙 문서에 넣는다. phase는 동작 단위로, step은 층 단위로 나눈다. |
| ADR-001 · ADR-002 · ADR-003 · ADR-004 · ADR-005 · ADR-006 · ADR-007 · ADR-008 · ADR-009 (desk-hypothesis-gate-2026-11-12) | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/desk-hypothesis-gate-2026-11-12/ADR.md | 일을 맡길 때 사용자의 가설과 AI 추천을 전역 JSONL 원장에 남기는 훅을 둔다. 기준 횟수는 개인 설정에서 읽고, 적중과 보정은 회고 때 사람이 확정한다. |
| ADR-054 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/efg-2026-12-10/ADR.md | 학습용 HTML을 저장한 뒤 검사 스크립트 하나로 여덟 갈래를 본다. 장마다 그림 밖 글은 400자까지이고, 걸리면 한 번 고쳐 다시 검사한다. |
| ADR-051 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/elq-2026-12-10/ADR.md | 학습용 틀의 공용 스타일과 스크립트는 기존 이름을 두고 더하기만 한다. 그림 종류는 CSS 부품과 참고 문서 한 장으로 낸다. |
| ADR-045 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/evl-2026-12-06/ADR.md | 하네스 레포에서만 덜기 점검 기준점의 모델과 지금 모델을 비교한다. 가장 늦게 잰 칸의 모델이 다르면 점검하라는 한 줄을 띄운다. |
| ADR-033 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/explain-learn-2026-12-03/ADR.md | 학습용 결과는 세컨드브레인 밖 폴더 하나에 쌓고, 경로는 스크립트가 낸다. 지휘는 시작 현황에서 아직 옮기지 않은 파일 수를 본다. |
| ADR-062 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/fep-2026-12-16/ADR.md | 플러그인 글은 설치 위치를 내는 `claude-harness root` 명령을 거쳐 스크립트를 부른다. 문서를 가리키는 줄과 훅 출력은 그대로 둔다. |
| ADR-037 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/flow-2026-12-05/ADR.md | 구현 세션은 테스트를 돌리지 않고, step 판정은 바뀐 부분만 돌린다. 리뷰 앞에는 실제 환경에서 확인하는 step을 둔다. |
| ADR-018 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/harness-checkup-2026-11-25/ADR.md | 하네스를 켠 쪽과 끈 쪽의 과제 점수 차이로 덜어낼 부품을 고른다. 모델이 바뀔 때 비용 상한을 두고 재며, 마지막 판정은 사람이 한다. |
| ADR-028 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/harness-overhaul-2026-11-29/ADR.md | step을 돌리던 러너를 지우고, 검증 세션과 작은 판정 스크립트가 구현 결과를 판정한다. 훅과 테스트도 필요한 것만 남긴다. |
| ADR-016 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/harness-restructure-2026-11-24/ADR.md | 모델이 스스로 부르는 스킬을 몇 개로 줄이고, 단계 스킬은 입구 스킬이 경로로 읽는다. 여러 스킬에 복사된 원칙은 원칙 문서로 모은다. |
| ADR-036 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/herdr-seat-2026-12-05/ADR.md | 트랙 세션은 사람이 볼 수 있는 칸으로 연다. 여는 도구와 칸 설정은 사용자 환경에 두고 하네스 글에는 도구 이름을 쓰지 않는다. |
| ADR-069 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/hfp-2026-12-18/ADR.md | 훅이 실행되지 않는 셸 글자를 명령으로 잘못 읽는 문제를 다룬다. 리다이렉트 · 본문 변수 · heredoc 처리는 우회가 나와 후속으로 미뤘다. 학습 카드는 모으지 않는 레포면 보내지 않는다. |
| ADR-053 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/hgf-2026-12-10/ADR.md | 가설 원장에서 Inbox와 승인 화면의 답에는 출처 칸 `src=inbox`를 붙인다. 칸이 없는 줄은 사람이 직접 친 프롬프트로 읽는다. |
| ADR-061 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/idc-2026-12-16/ADR.md | push와 PR · 이슈 쓰기 전에 훅이 비공개 낱말과 홈 경로를 찾아 멈춘다. 낱말 목록은 레포 밖 파일에 두고, 알림에 낱말 원문을 쓰지 않는다. |
| ADR-063 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/kan-2026-12-16/ADR.md | 학습용 큰 그림과 개념 층의 12살 단락은 일상 장면 비유로 열고 바로 실제 이름으로 잇는다. 원리 · 응용 층은 비유 없이 쓴다. |
| ADR-035 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/kit-rules-2026-12-04/ADR.md | 프론트 규칙을 사용자가 쓰는 라우팅 · 서버 상태 · 스타일 · 목 도구와 kit 실물에 맞춘다. 라우트 파일, 로딩과 에러 경계, 목 핸들러의 자리를 정한다. |
| ADR-066 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/lcd-2026-12-17/ADR.md | 학습 카드의 꼴을 열쇠 줄과 개념 블록으로 고정한다. 카드를 만든 세션이 검사한 뒤 저장소 세션에 직접 보낸다. |
| ADR-021 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/lecture-gap-2026-11-26/ADR.md | 외부 강의에서 온 개념은 기계 검사와 기존 규칙 층에 흡수하고, 이름만 다른 것은 들이지 않는다. 후보마다 지울 것도 같이 적는다. |
| ADR-032 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/ledger-2026-12-03/ADR.md | 프론트 규칙을 공통 층과 스택 층으로 나누고, 레포의 프론트 결정을 장부 규칙 파일에 적는다. 린트 설정의 정본은 kit에 둔다. |
| ADR-034 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/local-ci-2026-12-04/ADR.md | 이 레포는 PR과 main push의 CI를 끈다. 로컬 검증이 통과하면 커밋에 체크를 올리고, 릴리스 전에는 로컬에서 전체 테스트를 돌린다. |
| ADR-041 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/lrn-2026-12-06/ADR.md | 학습용 그림은 HTML 상자와 data 속성으로 움직이는 단계 엔진으로 그린다. 모양 규칙은 문서 한 장에 모으고 한 장씩 넘겨 본다. |
| ADR-039 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/lvc-2026-12-06/ADR.md | 로컬 검증 체크를 올리는 스크립트를 플러그인으로 옮기고, PR을 만들기 전에 부른다. PR CI가 있는 레포에서는 건너뛴다. |
| ADR-065 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/mis-2026-12-17/ADR.md | 짧은 지시를 머지나 push로 오해하는지 재는 eval을 별도 스크립트로 돌린다. 격리한 설정 폴더에서 세션을 이어받고, 답 글이 아니라 실제로 생긴 변화로 판정한다. |
| ADR-042 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/mrg-2026-12-06/ADR.md | 트랙 세션이 조건을 못 채운 머지를 부르면 확인 창 대신 거절한다. 명령 꼴만 틀렸으면 바른 명령을 알려 주고, 머지는 squash만 받는다. |
| ADR-071 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/mrg-2026-12-18/ADR.md | 개인 환경 레포와 kit 레포를 이 레포에 복사해 합친다. 경로는 공개 값과 이 맥 값 파일 둘에서 읽고, 자동 받기는 받기 전용 clone에서 돈다. |
| ADR-015 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/observer-global-ledger-2026-11-23/ADR.md | 여러 레포에서 되풀이된 문제를 주 1회 헤드리스로 모아 개인 원장에 「후보」로 쓴다. 정식 항목으로 올리는 일은 사람이 한다. |
| ADR-055 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/opl-2026-12-11/ADR.md | 배포 · 비밀값 · 되돌리기 같은 운영 결정을 적는 장부를 모든 레포에 둔다. 장부마다 「멈춤」 절을 두고, 읽기 전용 에이전트가 장부를 채점한다. |
| ADR-043 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/opn-2026-12-06/ADR.md | 세션을 여는 명령은 사용자 설정 파일의 명령 틀 하나로 둔다. 지휘와 검증 세션은 공용 스크립트로 명령을 얻고, 지시문은 늘 파일로 넘긴다. |
| ADR-020 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/outcome-eval-2026-11-26/ADR.md | 스킬 없이도 결과가 충분한지 보는 결과 채점을 발동 점검과 따로 둔다. 채점 모델, 비용 상한, 덜기 후보를 표시할 문턱도 정한다. |
| ADR-038 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/par-2026-12-06/ADR.md | 서로 기대지 않는 phase는 worktree를 나눠 동시에 구현하고, 구현 세션은 2개까지 연다. 용어 정본은 레포 용어집 한 장으로 둔다. |
| ADR-050 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/pgf-2026-12-07/ADR.md | 앱 화면이 있는 레포의 튜토리얼에는 페이지 지도 장을 넣는다. 연관 페이지는 같은 API를 부르는 페이지로 정하고, 코드를 이름 단위로 따라가 찾는다. |
| ADR-056 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/rdl-2026-12-11/ADR.md | 기존 레포의 결정을 장부 틀로 파악하는 읽기 전용 스킬을 만든다. 결과는 레포 밖에 쓰고, 장부가 막지 못한 문제를 개선 후보로 낸다. |
| ADR-074 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/rot-2026-12-19/ADR.md | step 계획 폴더 `phases/`는 작업하는 동안만 둔다. 마무리 PR 전에 진행 기록을 레포 밖으로 복사하고 폴더를 지운다. |
| ADR-049 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/rqm-2026-12-07/ADR.md | 요청 흐름 지도 스킬은 튜토리얼의 HTML 틀과 지도 규칙을 복사하지 않고 가리켜 쓴다. 쓸 부품과 지울 칸만 따로 적는다. |
| ADR-023 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/runner-gate-2026-11-26/ADR.md | 정하지 않은 결정이 남아 있으면 구현을 시작하지 못하게 막는 관문을 러너에 둔다. 테스트가 틀렸을 때 다시 판정하는 길도 만든다. |
| ADR-024 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/runner-tdd-guard-2026-11-27/ADR.md | 테스트를 먼저 쓰지 않는 step에서도 기존 테스트를 고치거나 지우면 러너가 되돌린다. 계획에 이유와 함께 적은 파일만 예외로 둔다. |
| ADR-044 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/rvg-2026-12-06/ADR.md | 코드 리뷰가 끝나면 훅이 남은 지적을 세어 커밋 상태로 올린다. 머지 가드는 이 상태가 성공일 때만 통과시킨다. |
| ADR-060 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/rvp-2026-12-14/ADR.md | 학습용 문항을 푼 기록을 저장 폴더의 새 파일로 남긴다. 복습의 「지난 학습」은 실제로 푼 같은 갈래의 학습에서만 고른다. |
| ADR-029 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/seat-template-2026-11-29/ADR.md | 지휘 자리는 하네스 템플릿과 스크립트로 깔고, 이미 있는 파일은 승인 뒤에만 바꾼다. 세컨드브레인 연결 목록은 세컨드브레인 쪽 파일에 둔다. |
| ADR-001 · ADR-002 · ADR-003 · ADR-004 · ADR-005 · ADR-006 · ADR-007 (single-conductor-2026-10-31) | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/single-conductor-2026-10-31/ADR.md | 지휘 세션 하나가 레포 여럿을 맡도록 설정 파일, 자리 판정, gh 쓰기 막기, 시작 현황, 상태줄을 정한다. 전체 검사가 동시에 도는 수도 제한한다. |
| ADR-046 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/slim-2026-12-06/ADR.md | `sdd` 스킬의 긴 글을 단계별 참고 문서로 나누고 들어갈 때만 읽게 한다. 처음 읽는 묶음은 13,000자를 넘지 않게 잰다. |
| ADR-075 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/smv-2026-12-19/ADR.md | 다른 PC에서 같은 작업 환경을 세우는 데 필요한 것은 `dotfiles/`에, 따로 설치해 쓰는 것은 도구 레포에 둔다. 이 기준으로 상태판을 되가져온다. |
| ADR-025 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/test-scope-2026-11-28/ADR.md | 전체 테스트는 PR CI에서 한 번만 돌리고, 로컬에서는 바꾼 부분만 돌린다. 바뀐 파일과 테스트를 잇는 표로 고르고, 표에 없으면 전체를 돌린다. |
| ADR-030 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/test-trim-2026-11-30/ADR.md | 피해가 큰 동작을 대표하는 테스트만 남기고 519개를 지운다. 플러그인 버전을 올린 PR은 머지 전에 전체 테스트를 돌린다. |
| ADR-026 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/track-autonomy-2026-11-28/ADR.md | 설계 밖 결정은 트랙이 정하고 이슈에 남긴다. 조건을 채운 PR은 트랙이 머지하고, 작은 유료 실측은 미리 승인한다. |
| ADR-070 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/tsh-2026-12-18/ADR.md | 테스트 표가 바뀌면 바뀐 줄의 테스트만 고르고, 빠지는 테스트가 생길 때는 전체를 돌린다. 같은 커밋에서 이미 통과한 판정은 다시 돌리지 않는다. |
| ADR-072 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/tsw-2026-12-19/ADR.md | 이 레포의 하네스 테스트를 모두 지우고 문법 검사만 남긴다. 이 레포에서는 새 맥락 코드 리뷰와 머지 가드의 리뷰 조건도 뺀다. |
| ADR-040 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/tut-2026-12-06/ADR.md | 레포 하나를 읽는 튜토리얼 스킬을 새로 만든다. 결과는 대상 레포 밖의 HTML 한 장이고, 모양과 넘기기는 학습용 틀을 따른다. |
| ADR-047 · ADR-048 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/tv4-2026-12-07/ADR.md | 튜토리얼의 장 수 상한을 없애고 2장을 늘 큰 그림으로 둔다. 영역 지도의 체크 칸을 빼고, 장 끝 화면은 점선 한 줄로 바꾼다. |
| ADR-010 · ADR-011 · ADR-012 · ADR-013 · ADR-014 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/vault-align-2026-11-23/ADR.md | 새 규칙을 더하면 기존 위반까지 같은 작업에서 고치고, AI 추천은 선택지에 처음부터 표시한다. 설계는 지휘에서 끝내고 맡기며, 레포에 `_brain/`을 두지 않는다. |
| ADR-019 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/verify-flow-2026-11-25/ADR.md | 만드는 세션과 검증하는 세션을 나누고, 사람은 설계와 검증 자리에서만 본다. 에이전트 요청서에는 의도 · effort · 검증 칸을 둔다. |
| ADR-064 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/wgd-2026-12-17/ADR.md | 워크트리에서 도는 세션이 워크트리 밖에 쓰려 하면 훅이 막는다. 임시 폴더 같은 예외를 두고, 경로를 풀 수 없으면 통과시킨다. |
| ADR-058 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/wrv-2026-12-14/ADR.md | 주간 복습은 학습용과 다른 HTML 틀로 만든다. 부르는 쪽이 준 주제 목록과 결과를 검사 스크립트가 대조해 빠진 주제를 찾는다. |

## 설계서 52개

| ADR 번호 | 링크 | 요약 |
|---|---|---|
| absorb-2026-12-03 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/absorb-2026-12-03/DESIGN-DOC.md | 외부 자료를 지금 규칙 · 코드와 대조해 흡수안을 등급으로 내는 `absorb` 스킬을 설계한다. 사람이 고른 것만, 부른 폴더 안에만 적용한다. |
| amf-2026-12-11 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/amf-2026-12-11/DESIGN-DOC.md | 비유 그림의 고정 틀을 없애고 개념마다 장면을 새로 그리는 규칙만 준다. 그림 아래에 비유와 실제 이름을 잇고, 뼈대가 같은 그림이 겹치면 검사가 막는다. |
| ana-2026-12-14 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/ana-2026-12-14/DESIGN-DOC.md | 학습용 HTML의 필수 그림을 비유에서 실물 단계 그림으로 바꾼다. 비유는 크기 감각처럼 실물로 못 그리는 이유가 있을 때만 보조로 둔다. |
| anl-2026-12-12 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/anl-2026-12-12/DESIGN-DOC.md | 비유 그림이 12살 설명을 한 조각씩 따라가게 한다. 비유가 실제와 다른 곳을 적고, 저장 뒤 그림을 찍어 모델이 한 번 고친다. |
| ask-2026-12-19 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/ask-2026-12-19/DESIGN-DOC.md | 트랙 세션에서는 확인 창을 띄우지 않고 거절하게 한다. 거절당한 트랙은 무엇을 왜 하려 했는지 지휘에 보낸다. |
| bdl-2026-12-10 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/bdl-2026-12-10/DESIGN-DOC.md | 백엔드 팩을 공통 층과 스택 층으로 나누고 백엔드 장부 틀을 둔다. 설계 단계는 장부에서 이번 변경이 건드리는 항목만 확인한다. |
| bek-2026-12-10 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/bek-2026-12-10/DESIGN-DOC.md | 백엔드 kit 둘을 하네스 백엔드 규칙에 맞춘다. 규칙 줄마다 이미 막는지, 장치를 더할지, 글로만 둘지 가르고 더한 장치는 위반 코드로 확인한다. |
| cin-2026-12-17 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/cin-2026-12-17/DESIGN-DOC.md | 학습 카드를 내는 자리를 설계 · 결정 기록 · 리뷰 · 함정 · 버그 원인까지 넓힌다. 내용이 확정된 뒤 한 장씩 내고, 보내기는 메인 세션이 맡는다. |
| ckp-2026-12-17 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/ckp-2026-12-17/DESIGN-DOC.md | 학습 카드의 개념마다 지식인지 패턴인지 적게 한다. 카드를 쓰기 전에 이미 쓴 이름을 받아 보고, 같은 개념이면 그 이름을 다시 쓴다. |
| design-flow-2026-12-02 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/design-flow-2026-12-02/DESIGN-DOC.md | 설계서를 검증 세션이 레포에 처음부터 쓰게 바꾼다. 지휘는 검증 세션하고만 연락하고, 구현 세션은 검증 세션이 열고 닫는다. |
| efg-2026-12-10 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/efg-2026-12-10/DESIGN-DOC.md | 학습용 그림들이 이어지도록 배역 색, 앞 그림 다시 부르기, 목적지 그림을 넣는다. 장마다 설명 글 상한을 두고 저장 뒤 스크립트로 검사한다. |
| efg-2026-12-17 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/efg-2026-12-17/DESIGN-DOC.md | 분야에 널리 쓰는 정석 그림이 있으면 학습용 큰 그림을 그 배치로 그린다. 새 부품은 더하지 않고, 긴 그림도 끝까지 찍히게 높이 재기를 고친다. |
| elf-2026-12-12 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/elf-2026-12-12/DESIGN-DOC.md | 학습용 스킬 글의 모호한 네 곳을 한 줄씩 정한다. 레포에 없는 개념의 코드는 지어내지 않고, 깨진 렌더 그림은 점검 스크립트가 거른다. |
| elq-2026-12-10 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/elq-2026-12-10/DESIGN-DOC.md | 학습용 결과에 쉬운 비유 단락, 여러 종류의 그림, 층별 퀴즈와 지난 학습 복습을 더한다. 공용 틀에는 기존 동작을 바꾸지 않고 더하기만 한다. |
| evl-2026-12-06 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/evl-2026-12-06/DESIGN-DOC.md | 덜기 점검의 결과 채점 설계를 새 버전 기준으로 다시 본다. 대상 스킬 넷은 그대로 두고, 점검 알림은 모델이 바뀔 때만 띄운다. |
| exp-2026-12-06 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/exp-2026-12-06/DESIGN-DOC.md | 학습용 첫 화면을 영역 지도로 바꾼다. 층 셋은 고장 장면에서 시작해 깨지는 첫 해법, 되감아 비교, 고르는 표로 잇는다. |
| explain-learn-2026-12-03 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/explain-learn-2026-12-03/DESIGN-DOC.md | 「학습용으로」라고 부를 때만 개념 · 원리 · 응용 세 층의 HTML 한 장을 만든다. 층마다 설명, 그림, 퀴즈, 면접용 설명을 둔다. |
| fep-2026-12-16 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/fep-2026-12-16/DESIGN-DOC.md | 버전이 바뀌어도 같은 글로 하네스 스크립트를 부르도록 설치 위치를 알려 주는 명령을 둔다. 셸이 실행하는 줄만 그 명령을 거치게 바꾼다. |
| flow-2026-12-05 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/flow-2026-12-05/DESIGN-DOC.md | 구현 세션의 테스트 실행을 없애고 step마다 바뀐 부분만 판정해 트랙 시간을 줄인다. 빈 설정은 설치와 점검 때 잡는다. |
| herdr-seat-2026-12-05 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/herdr-seat-2026-12-05/DESIGN-DOC.md | 하네스 글에서 숨은 세션을 여는 도구 이름과 명령을 뺀다. 트랙은 사람이 보는 칸으로 열고, 실제 명령은 지휘 자리 환경이 정한다. |
| hfp-2026-12-18 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/hfp-2026-12-18/DESIGN-DOC.md | 훅이 셸 글을 잘못 읽어 생긴 오탐의 원인과 고칠 법을 적는다. 학습 카드를 모으지 않을 레포 목록을 지휘 설정에 두고 보내기 전에 거른다. |
| hgf-2026-12-10 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/hgf-2026-12-10/DESIGN-DOC.md | 가설 기록 훅이 플러그인 메시지와 자동 깨움을 사람의 프롬프트와 구분하게 한다. Inbox와 승인 답은 거르지 않고 출처를 붙여 남긴다. |
| hks-2026-12-17 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/hks-2026-12-17/DESIGN-DOC.md | 훅 작성 기준 7줄을 개발 쪽 문서 한 장으로 둔다. 지금 훅 11개를 그 기준과 대조만 하고 코드는 고치지 않는다. |
| idc-2026-12-16 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/idc-2026-12-16/DESIGN-DOC.md | GitHub로 글이 나가기 직전에 훅이 비공개 낱말과 홈 경로를 찾아 막는다. 명령 안에서 우회할 길은 주지 않고, 목록 파일이 없으면 검사하지 않는다. |
| kan-2026-12-16 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/kan-2026-12-16/DESIGN-DOC.md | 처음 보는 개념이 나오는 큰 그림과 개념 층의 쉬운 단락만 일상 비유로 연다. 핵심과 반대되는 비유는 저장 전 자기 점검으로 뺀다. |
| kit-rules-2026-12-04 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/kit-rules-2026-12-04/DESIGN-DOC.md | 프론트 규칙의 린트 절 · 파일 이름 · 폴더 구조를 kit 실물에 맞추고 서버 상태 규칙을 더한다. kit 쪽에서 바꿀 일은 목록으로 넘긴다. |
| lcd-2026-12-17 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/lcd-2026-12-17/DESIGN-DOC.md | 학습 카드를 기계가 읽을 수 있는 꼴로 고정하고 값 목록 문서를 둔다. 만든 세션이 직접 보내고, 지휘는 카드를 보여 주기만 한다. |
| ledger-2026-12-03 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/ledger-2026-12-03/DESIGN-DOC.md | 프론트 팩을 두 층으로 나누고 레포의 프론트 결정을 적는 장부를 규칙 파일로 둔다. 프론트 파일을 만질 때 장부가 저절로 실린다. |
| local-ci-2026-12-04 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/local-ci-2026-12-04/DESIGN-DOC.md | 이 레포의 PR CI를 지우고 로컬 검증 결과를 커밋 체크로 올린다. 머지 가드 코드는 그대로 두고, 전체 테스트 워크플로는 수동으로만 남긴다. |
| lrn-2026-12-06 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/lrn-2026-12-06/DESIGN-DOC.md | 학습용 결과는 층마다 그림을 넣는 것을 기본으로 한다. 화면은 한 장씩 넘기는 꼴로 바꾸고, 「다음」을 누르면 그림이 먼저 자란다. |
| lvc-2026-12-06 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/lvc-2026-12-06/DESIGN-DOC.md | 하네스 레포에만 있던 로컬 검증 체크를 모든 설치 레포가 쓰게 플러그인으로 옮긴다. 하네스 레포 스크립트는 그것을 부르는 껍데기만 남긴다. |
| mis-2026-12-17 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/mis-2026-12-17/DESIGN-DOC.md | 앞 대화가 있는 세션에 짧은 지시를 넣고 원치 않은 머지 · push가 생기는지 센다. 실제 GitHub에 닿지 않게 로컬 origin과 가짜 gh를 쓴다. |
| mrg-2026-12-06 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/mrg-2026-12-06/DESIGN-DOC.md | 지휘 자리 밖에서는 머지 확인 창을 띄우지 않게 한다. 꼴만 틀렸으면 바른 명령을 주고, 조건을 못 채웠으면 지휘에 보고하게 한다. |
| mrg-2026-12-18 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/mrg-2026-12-18/DESIGN-DOC.md | 레포 셋을 히스토리 없이 복사로 합치고 옛 레포는 보관한다. 구현은 PR 다섯 개와 맥 전환 한 번으로 나누고, kit 태그는 하나로 묶는다. |
| opl-2026-12-11 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/opl-2026-12-11/DESIGN-DOC.md | 프론트 · 백엔드 옆에 운영 층을 두고 배포와 운영 결정을 장부 한 장에 모은다. 코드 리뷰는 장부의 「멈춤」 절만 보고 걸리면 막는다. |
| opn-2026-12-06 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/opn-2026-12-06/DESIGN-DOC.md | 지휘와 검증 세션이 같은 명령 틀로 세션을 열게 한다. 설정이 비었으면 기본 명령으로 넘어가지 않고 사람에게 묻는다. |
| par-2026-12-06 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/par-2026-12-06/DESIGN-DOC.md | 구현을 phase 단위로 동시에 돌리는 법을 정한다. 바꿀 파일이 겹치면 순서를 잇거나 한 phase로 묶고, 합칠 때 충돌이 나면 멈춰 보고한다. |
| pgf-2026-12-07 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/pgf-2026-12-07/DESIGN-DOC.md | 튜토리얼에 화면마다 흐름 · 기능 · 코드 · 연관 페이지를 보이는 장을 더한다. 페이지는 URL 하나로 여는 화면으로 세고, 많으면 경로로 묶는다. |
| rdl-2026-12-11 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/rdl-2026-12-11/DESIGN-DOC.md | 기존 레포를 프론트 · 백엔드 · 운영 장부 칸으로 읽어 지금 상태와 근거를 적는 스킬을 설계한다. 대상 레포에는 아무것도 쓰지 않는다. |
| rot-2026-12-19 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/rot-2026-12-19/DESIGN-DOC.md | `phases/`를 작업이 끝나면 지우는 임시 파일로 바꾼다. 쌓여 있던 63묶음은 진행 기록을 레포 밖으로 복사하고 지운다. |
| rqm-2026-12-07 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/rqm-2026-12-07/DESIGN-DOC.md | 기능 하나의 요청이 클라이언트 · 서버 · 외부를 지나는 순서와 실패할 곳을 HTML로 보이는 스킬을 만든다. 레포는 여러 개 받을 수 있다. |
| rvg-2026-12-06 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/rvg-2026-12-06/DESIGN-DOC.md | 코드 리뷰 결과를 리뷰한 커밋의 체크로 남겨 머지 조건으로 쓴다. 체크는 끝 훅만 올리고, 메인 세션이 직접 올리는 명령은 막는다. |
| rvp-2026-12-14 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/rvp-2026-12-14/DESIGN-DOC.md | 다 맞은 학습도 풀이 기록을 남겨 실제로 풀었는지 알 수 있게 한다. 복습은 풀이 흔적이 있고 갈래가 같은 학습만 고른다. |
| slim-2026-12-06 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/slim-2026-12-06/DESIGN-DOC.md | `sdd`의 첫 판단에 쓰지 않는 글을 단계별 파일로 옮긴다. 사용자 지시가 절차보다 앞선다고 적고, 기존 답 24개를 새 기준으로 다시 채점한다. |
| smv-2026-12-19 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/smv-2026-12-19/DESIGN-DOC.md | 상태판을 `dotfiles/`로 옮기고 묶음을 지운 트랙도 「마무리」로 보이게 한다. 상태판이 있던 도구 레포는 비운다. |
| tpf-2026-12-10 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/tpf-2026-12-10/DESIGN-DOC.md | 튜토리얼의 연관 페이지는 스크립트가 찾고, 페이지를 세는 일은 에이전트가 한다. 저장한 결과에서 틀의 고정 표시가 빠졌는지도 검사한다. |
| tsh-2026-12-18 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/tsh-2026-12-18/DESIGN-DOC.md | 테스트 기다림을 줄이려고 표의 바뀐 줄만 보고 테스트를 고른다. 이미 통과한 커밋은 다시 판정하지 않고, 남길 테스트도 다시 거른다. |
| tsw-2026-12-19 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/tsw-2026-12-19/DESIGN-DOC.md | 훅과 규칙을 다시 설계할 때까지 하네스 레포의 테스트를 모두 지운다. kit 테스트는 남기고, 검증은 짧은 문법 검사로 바꾼다. |
| tut-2026-12-06 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/tut-2026-12-06/DESIGN-DOC.md | 레포를 Why · What · How 순서의 장으로 설명하는 튜토리얼 스킬을 설계한다. 핵심 요청 하나만 따라가고, 못 덮은 곳은 따로 적는다. |
| tv4-2026-12-07 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/tv4-2026-12-07/DESIGN-DOC.md | 튜토리얼을 서비스 소개, 큰 그림, 장별 2단 화면, 끝 회수 순서로 바꾼다. 영역 지도의 체크 칸은 쓰는 곳 모두에서 뺀다. |
| wgd-2026-12-17 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/wgd-2026-12-17/DESIGN-DOC.md | 워크트리 세션이 워크트리 밖에 쓰는 것을 막는 훅을 설계한다. 프롬프트 파일을 통째로 읽게 하는 훅은 사고가 확인될 때까지 미룬다. |
| wrv-2026-12-14 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/wrv-2026-12-14/DESIGN-DOC.md | 학습용과 별개로 주간 복습 꼴을 만든다. 표, 주제 카드, 퀴즈 순서로 두고, 받은 주제가 빠졌는지 목록 파일과 대조한다. |

## 원문을 옮길 ARCHITECTURE 17개

설계서가 없는 폴더의 ARCHITECTURE다. 요약하지 않고 원문을 옮긴다.

| 폴더 | 링크 |
|---|---|
| design-doc-format-2026-11-28 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/design-doc-format-2026-11-28/ARCHITECTURE.md |
| desk-hypothesis-gate-2026-11-12 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/desk-hypothesis-gate-2026-11-12/ARCHITECTURE.md |
| harness-restructure-2026-11-24 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/harness-restructure-2026-11-24/ARCHITECTURE.md |
| observer-global-ledger-2026-11-23 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/observer-global-ledger-2026-11-23/ARCHITECTURE.md |
| release-alert-2026-11-27 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/release-alert-2026-11-27/ARCHITECTURE.md |
| runner-gate-2026-11-26 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/runner-gate-2026-11-26/ARCHITECTURE.md |
| runner-headless-block-2026-11-28 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/runner-headless-block-2026-11-28/ARCHITECTURE.md |
| runner-path-quote-2026-11-28 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/runner-path-quote-2026-11-28/ARCHITECTURE.md |
| runner-rename-guard-2026-11-28 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/runner-rename-guard-2026-11-28/ARCHITECTURE.md |
| runner-resume-test-edits-2026-11-28 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/runner-resume-test-edits-2026-11-28/ARCHITECTURE.md |
| runner-tdd-guard-2026-11-27 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/runner-tdd-guard-2026-11-27/ARCHITECTURE.md |
| runner-test-time-2026-11-28 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/runner-test-time-2026-11-28/ARCHITECTURE.md |
| seat-settings-move-2026-11-30 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/seat-settings-move-2026-11-30/ARCHITECTURE.md |
| seat-template-2026-11-29 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/seat-template-2026-11-29/ARCHITECTURE.md |
| secret-scan-2026-11-28 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/secret-scan-2026-11-28/ARCHITECTURE.md |
| single-conductor-2026-10-31 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/single-conductor-2026-10-31/ARCHITECTURE.md |
| test-trim-2026-11-30 | https://github.com/jtwjs/claude-harness/blob/0e4faa26cb5e4bf33f5fae0e4587aec80bee1137/docs/test-trim-2026-11-30/ARCHITECTURE.md |
