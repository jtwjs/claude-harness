---
paths: ["**/entity/**", "**/repository/**", "**/*Repository.kt", "**/*Entity.kt", "**/*.entity.ts", "**/*.repository.ts", "**/db/migration/**", "**/migrations/**", "**/resources/application*.yml", "**/resources/application*.yaml"]
checked: 2026-12-20
---

# DB 규칙

> 두 스택 공통이다. 도구 · ORM 글자는 스택 규칙에 있다. `(사람)`은 지켰는지를 코드로는 못 본다는 표시다. 에이전트도 똑같이 지킨다.

## 스키마

- **[db-migration-only]** 스키마는 마이그레이션 파일로만 바꾼다. ORM이 고치게 두지 않고, 엔티티와 스키마가 어긋나면 기동이 실패하게 한다. 안 그러면 어느 환경이 어떤 모양인지 모르게 된다 (장치: config `**/application.yml` "ddl-auto: validate" @ `**/resources/application*.yml`)
- **[db-version-timestamp]** 버전은 시각(`20261008120000`)으로 짓는다. 순번은 두 브랜치가 같은 번호를 만든다. 이미 있는 순번 파일은 그대로 둔다 (냄새 예외 `inconsistent_patterns` · `leftover_code`)
- **[db-version-order]** (사람) 열린 PR에 더 이른 버전이 있으면 내 마이그레이션을 운영에 먼저 적용하지 않는다. 그 PR의 파일이 순서 밖으로 거부된다. 이미 적용했으면 열린 PR의 버전을 뒤로 옮긴다
- **[db-two-step-change]** 칼럼 삭제는 두 배포로 나눈다: 코드에서 안 쓰기 → 다음 배포에서 삭제. `CLAUDE.md`에 「지킬 사용자 · 데이터 · 이 프로젝트를 부르는 다른 시스템이 아직 없다」는 줄이 있을 때만 한 배포에서 지운다. 그때도 지우기 전에 운영 배포나 운영 DB의 흔적을 보고, 있으면 멈추고 묻는다. 그 줄이 낡았으면 운영 데이터가 지워진다. 새 칼럼은 NULL 허용이나 DEFAULT로 먼저 넣는다. 배포는 마이그레이션이 앱보다 먼저다
- **[db-applied-immutable]** 이미 적용된 마이그레이션 파일은 고치지 않고 새 파일로 되돌린다. 고치면 이미 적용한 환경과 파일이 어긋난다

## 이름

- **[db-names]** 테이블은 단수 명사, PK는 `{테이블}_id`, 인덱스는 `uk_{테이블}_{칼럼}` · `idx_{테이블}_{칼럼}`이다. 자연 키는 PK가 아니라 UNIQUE로 둔다
- **[db-same-role-same-name]** 같은 역할의 칼럼은 이름이 같다(`created_at` · `updated_at`). 새로 만들기 전에 이미 있는지 찾는다 (냄새 `inconsistent_patterns`)
- **[db-comment-readable]** COMMENT는 처음 보는 사람이 그것만 읽고 알게 쓴다. 내부 줄임말만 적지 않는다. 코드 값은 값마다 뜻을 붙인다(`mute(음소거 중) | cap(상한 초과)`)
- **[db-explicit-collation]** 새 테이블은 엔진 · 문자셋 · 콜레이션을 적는다. 기존 테이블과 다르면 조인이 실패한다

## 저장 값

- **[db-enum-by-name]** enum은 이름으로 저장한다. 번호로 저장하면 순서가 바뀔 때 옛 행이 에러 없이 다른 값으로 읽힌다 (장치: archunit `entityEnumsAreStoredByName` @ `**/*.kt`)
- **[db-zoned-time]** 시각은 시간대 있는 타입으로 다룬다. 없으면 서버의 시간대에 기댄다 (장치: archunit `noLocalDateTime` @ `**/*.kt`)
- **[db-session-timezone]** 세션 시간대는 커넥션 풀 초기 SQL로, 기존 데이터가 쓰인 시간대에 고정한다. `DATETIME` · `CURRENT_TIMESTAMP`는 넣는 세션의 시간대를 따른다
- **[db-aggregate-null-row]** `MAX` 같은 집계는 목록으로 읽고 첫 값을 꺼낸다. 행이 없어도 NULL 한 행이 와서, 한 행을 기대하는 읽기가 터진다
- **[db-no-comma-ids]** 다른 서비스의 식별자 여럿을 콤마 문자열로 저장하지 않고 조인 테이블로 둔다. 콤마로 두면 조인도 제약도 못 건다

## 상태와 동시성

- **[state-transition-table]** status 칸은 enum과 허용 전이표(enum 옆 주석이나 ADR)를 둔다. 허용 안 된 전이는 서비스에서 409로 막는다
- **[state-unique-twice]** 중복은 앱 검사(409)와 DB 유니크 두 겹으로 막는다. 앱 검사만 두면 두 요청이 그것을 동시에 통과한다. MySQL의 「살아 있는 행만 유일」은 생성 칼럼 `live_key = IF(status IN (끝난 값), NULL, 1)`을 두고 `UNIQUE(<같이 유일할 칼럼>, live_key)`를 건다(유니크는 NULL을 여러 개 허용한다)
- **[state-conditional-update]** 워커끼리 같은 행을 집는 일은 조건부 UPDATE(`… WHERE id=? AND status='QUEUED'`)로 풀고, 바뀐 행이 0이면 물러난다

## 접속 · 테스트

- **[db-check-host]** (사람) 실행 · 쿼리 전에 접속 호스트가 어디인지 확인한다. 프로필 이름은 실제 접속지를 보장하지 않는다
- **[db-same-engine-test]** 쿼리 · 트랜잭션 테스트의 DB는 운영과 같은 엔진이다. 인메모리 대체 DB(H2 등)는 쓰지 않는다. 방언 · JSON · 인덱스가 다르다
