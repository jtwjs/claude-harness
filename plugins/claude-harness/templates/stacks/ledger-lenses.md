# 큰 틀 체크리스트 — 관점에서 장부 묶음으로

관점마다 맡는 프론트 · 백엔드 · 디자인 · 운영 장부 묶음을 잇는 지도다(하네스 레포 ADR-052 D5).

- 언제 쓰나: `sdd` 설계를 시작할 때 훑어 이번 변경이 건드리는 관점을 고르고, 그 관점의 묶음만 장부에서 읽는다. `harness-init`이 장부를 다 쓴 뒤에도 빠진 관점이 없는지 한 번 본다
- 채점 기준(`fe/ledger/checkpoints.md` · `be/ledger/checkpoints.md` · `design/ledger/checkpoints.md` · `ops/ledger/checkpoints.md`)은 장부를 다 쓴 뒤 쓴 결정이 맞는지 보는 목록이고, 이 표는 과제마다 볼 관점을 고르는 목록이다
- 레포에 복사하지 않는다

| 관점 | 묻는 것 | 프론트 장부 묶음 | 백엔드 장부 묶음 | 디자인 장부 묶음 | 운영 장부 묶음 |
|---|---|---|---|---|---|
| 사용자 행동 분석 | 이 변경이 쓰이는지 무엇으로 아나? | `frontend.md` 「제품 계측」 | `backend-ops.md` 「운영」 | 없음 | 없음 |
| 구조와 API | 이 변경이 페이지 · 모듈 · API 꼴을 새로 만들거나 바꾸나? | `frontend.md` 「역할과 페이지」 · `frontend.md` 「화면 구조」 | `backend.md` 「API」 · `backend.md` 「구조」 | 없음 | 없음 |
| 화면의 모양과 말 | 이 변경이 다른 화면에서도 같아야 하는 모양 · 동작 · 말을 정하나? | `frontend.md` 「화면 구조」 | 없음 | `design.md` 「정본과 범위」 · `design.md` 「화면을 넘는 동작」 · `design.md` 「문구」 · `design.md` 「확인」 | 없음 |
| 보안 | 누가 할 수 있고, 무엇이 밖으로 새나? | `frontend.md` 「로그인과 보안」 | `backend.md` 「인증과 인가」 · `backend-data.md` 「서비스 사이」 · `backend-ops.md` 「설정과 작업」 · `backend-ops.md` 「경계와 운영 기동」 | 없음 | `operations.md` 「권한과 비밀값」 |
| 성능 | 느려졌는지 판단할 숫자 목표가 있나? | `frontend.md` 「성능 · 캐시 · 배포」 | `backend.md` 「첫 칸 다섯 질문」 · `backend-data.md` 「데이터」 · `backend-ops.md` 「설정과 작업」 | 없음 | `operations.md` 「비용과 용량」 |
| 데이터 정합성 | 두 번 처리되거나 동시에 바뀌어도 데이터가 맞나? | `frontend.md` 「서버 데이터와 폼」 | `backend-data.md` 「데이터」 · `backend-data.md` 「시간과 데이터 흐름」 | 없음 | 없음 |
| 오류와 실패 | 실패가 실패로 보이고, 화면은 그때 무엇을 보이나? | `frontend.md` 「서버 데이터와 폼」 | `backend.md` 「공통 처리」 · `backend.md` 「화면과의 계약」 · `backend-ops.md` 「실패를 실패로」 | `design.md` 「화면을 넘는 동작」 | 없음 |
| 외부 연동 | 바깥 호출이 느리거나 실패하거나 결과를 모를 때 어떻게 되나? | 없음 | `backend-data.md` 「서비스 사이」 · `backend-ops.md` 「설정과 작업」 | 없음 | 없음 |
| 테스트 | 결정마다 짝 테스트가 있고, 핵심 흐름이 실제 연동으로 도나? | `frontend.md` 「테스트와 확인」 | `backend-ops.md` 「테스트」 · `backend-ops.md` 「경계와 운영 기동」 | 없음 | 없음 |
| 배포와 되돌리기 | 스키마와 화면을 어떤 순서로 내고, 어떻게 되돌리나? | `frontend.md` 「성능 · 캐시 · 배포」 | `backend-data.md` 「배포와 되돌리기」 | 없음 | `operations.md` 「내보내기」 · `operations.md` 「되돌리기」 |
| 관측 | 안 돌거나 느려지면 누가 어떻게 아나? | `frontend.md` 「성능 · 캐시 · 배포」 | `backend-ops.md` 「운영」 · `backend-ops.md` 「조용한 장애」 | 없음 | `operations.md` 「알아차리기」 · `operations.md` 「실행과 상태」 · `operations.md` 「장애 대응」 |
| 비용과 복구 | 돈이 나가는 호출에 상한이 있고, 데이터를 잃으면 되살릴 수 있나? | 없음 | `backend-ops.md` 「비용과 복구」 | 없음 | `operations.md` 「데이터 지키기」 · `operations.md` 「비용과 용량」 |
