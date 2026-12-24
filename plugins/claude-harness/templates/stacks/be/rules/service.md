---
paths: ["**/service/**", "**/application/**", "**/worker/**", "**/scheduler/**", "**/listener/**", "**/*Service.kt", "**/*Worker.kt", "**/*Scheduler.kt", "**/*Listener.kt", "**/*.service.ts", "**/client/**", "**/*Client.kt", "**/*Gateway.kt", "**/*.client.ts"]
checked: 2026-12-20
---

# 서비스 규칙

> 두 스택 공통이다. 트랜잭션 어노테이션 · 로거 글자는 스택 규칙에 있다. 비밀값은 `secrets.md`에 있다.

## 트랜잭션

- **[job-no-remote-in-tx]** 트랜잭션 안에서 외부 HTTP · LLM · S3를 부르지 않는다. 먼저 부르고, 결과를 들고 짧은 트랜잭션으로 저장한다. 커넥션을 쥔 채 기다리면 풀이 바닥난다
- **[job-record-separately]** 실패해도 남아야 하는 기록(작업 원장 · 실패 로그)은 본 작업과 따로 커밋한다. 같이 커밋하면 본 작업이 되돌아갈 때 흔적도 사라진다
- **[job-after-commit]** 큐 발행 · 알림은 커밋 뒤에 한다. 먼저 발행하면 워커가 아직 없는 행을 읽는다

## 작업(잡)

- **[job-step-ledger]** 긴 작업은 단계마다 원장 한 행을 쓴다. 시작할 때 RUNNING을 먼저 커밋하고, 끝나면 소요 · 비용이나 에러를 적는다. 재시도는 `attempt`로 가른다. 어디서 멈췄는지 알아야 이어 간다
- **[job-idempotent]** 큐 소비자는 같은 메시지가 두 번 와도 결과가 같게 쓴다(조건부 UPDATE · 외부 ID 먼저 저장 · DB 유니크). 큐는 다시 배달한다
- **[job-external-once]** 바깥에 흔적이 남는 작업(업로드 · 결제 · 발송)은 동시성을 1로 두거나 외부 ID를 받자마자 저장한다. 안 그러면 두 번 결제되거나 두 번 나간다
- **[job-paid-one-entry]** 돈이 나가는 호출(LLM · 유료 API · 결제)은 입구 함수 하나로만 지나간다. 우회하면 한도와 기록이 빠진다. 구조 테스트로 막는다 (장치: archunit `paidClientsOnlyThroughGateway` @ `**/*.kt`)

## 실패

- **[fail-no-fake-success]** 0개 결과 · 빈 응답 · 판정 불가를 성공으로 넘기지 않는다. 실패로 기록하거나 「검토 필요」로 표시한다. 안 그러면 아무도 모르는 채 빈 결과가 쌓인다 (냄새 `inconsistent_failures`)

## 로그

- **[log-no-stdout]** 표준 출력에 찍지 않고 로거를 쓴다. 로거는 클래스마다 하나다. 표준 출력에는 레벨도 요청 ID도 안 붙는다 (장치: archunit `noStandardStreams` @ `**/*.kt`)
- **[log-request-id]** 로그의 모든 줄에 요청 ID를 붙인다. 한 요청을 끝까지 따라갈 수 있어야 한다
- **[log-levels]** 레벨은 사용자에게 영향이 간 것 ERROR · 재시도로 넘긴 것 WARN · 흐름 INFO · 값 덤프 DEBUG다. 섞이면 알림이 울어도 안 본다
- **[log-remote-failure]** 바깥 서비스 호출이 실패하면 상태 코드 · 처음 원인(`cause`를 끝까지 따라간 것) · 시간 초과였는지를 로그에 남긴다. 비밀번호 · 토큰 · 응답 내용 전체는 DEBUG로도 남기지 않는다. 겉 문장만 남으면 어디서 막혔는지 못 가린다
- **[log-fixed-message]** 로그 문장은 늘 같게 쓰고 바뀌는 값은 필드로 따로 붙인다. 로거의 자리표시(`{}`)로 넣는 것도 문장에 끼우는 것이다. 문장에 값을 끼우면 같은 일을 세거나 묶을 수 없다
