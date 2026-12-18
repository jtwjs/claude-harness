# ARCHITECTURE — bek

장치 목록과 판정 문장은 [DESIGN-DOC.md](DESIGN-DOC.md) §4-1, 파일 배치는 §4-2가 정본이다. 여기는 구현 때 갈리기 쉬운 자리만 적는다.

## 테스트 꼴

```
ArchRules (object, src/test)          ← 규칙 정의 한곳
  ├─ ArchitectureTest  : main 클래스에 건다 (DoNotIncludeTests)
  └─ ArchRulesTest     : archfixtures.<규칙>.bad → 위반 보고 / .good → 위반 0

ConventionFiles (검사 함수, src/test)  ← F1~F6: 입력 경로 → 위반 목록(List<String>)
  └─ ConventionFilesTest : 실제 kit 경로 → 빈 목록 / 임시 폴더 위반 파일 → 비지 않은 목록
```

- 위반 단언은 「예외가 났다」가 아니라 「그 규칙의 위반 보고가 나왔다」로 한다. ArchUnit은 `rule.evaluate(classes).hasViolation()`, 파일 검사는 위반 목록이 비지 않음과 위반 문구에 파일 이름이 들어 있음을 본다. 다른 이유(픽스처 import 실패 등)로 초록이 되는 것을 막는다.
- 픽스처는 규칙마다 패키지를 따로 둔다(`archfixtures.a3.bad` 등). 한 규칙의 bad가 다른 규칙 테스트에 섞이지 않게 한다.
- 픽스처 패키지는 `dev.stackkits.app` 밖이다. `@SpringBootTest` 엔티티 스캔이 픽스처 `@Entity`를 집지 않게 한다.

## enum 이름 있는 스키마 (F5 · 예시 수정)

- `domain/ArticleStatus`에는 swagger 어노테이션을 달지 않는다.
- 첫 시도: `ArticleResponse.status` 속성에 `@Schema(enumAsRef = true)`.
- 스냅샷에 `$ref`가 안 생기면 `common/`에 전역 설정을 둔다(swagger-core 모델 해석기의 enum-as-ref). 어느 쪽인지는 구현이 고르고 PR에 적는다.

## 스냅샷 · 생성 타입 재생성

- 스냅샷 재생성(`UPDATE_CONTRACTS=1 ./gradlew test --tests '*OpenApiContractTest'`)은 Testcontainers라 Docker가 필요하다. 로컬에 Docker가 없으면 「단계 계획」의 재생성 방법을 따른다.
- 웹 생성 타입은 `fullstack/apps/web`에서 Node 24로 `pnpm gen:api`.
