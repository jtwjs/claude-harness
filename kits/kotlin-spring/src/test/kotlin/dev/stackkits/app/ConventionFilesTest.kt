package dev.stackkits.app

import org.junit.jupiter.api.Nested
import org.junit.jupiter.api.Test
import org.junit.jupiter.api.io.TempDir
import java.nio.file.Files
import java.nio.file.Path
import kotlin.io.path.writeText
import kotlin.test.assertEquals
import kotlin.test.assertFailsWith
import kotlin.test.assertTrue

// 파일 · 클래스패스 규칙(F1~F6). 실제 kit 파일은 위반 0개, 일부러 어긴 임시 파일은 위반이 그 파일 이름과 함께 보고돼야 한다.
class ConventionFilesTest {
    private val migrations = Path.of("src/main/resources/db/migration")
    private val resources = Path.of("src/main/resources")
    private val openapi = Path.of("contracts/openapi.json")
    private val http = Path.of("http")

    @Nested
    inner class F1MigrationName {
        @Test
        fun `kit 마이그레이션은 타임스탬프 버전이다`() = assertEquals(emptyList(), ConventionFiles.migrationNameViolations(migrations))

        @Test
        fun `순번 · 짧은 숫자 · 밑줄 하나는 위반`(
            @TempDir dir: Path,
        ) {
            val bad = listOf("V2__add.sql", "V2026121012__short.sql", "V20261210120000_one_underscore.sql")
            bad.forEach { dir.resolve(it).writeText("SELECT 1;") }

            val violations = ConventionFiles.migrationNameViolations(dir)

            bad.forEach { name -> assertTrue(violations.any { it.contains(name) }, "$name 을 못 잡았다: $violations") }
        }

        @Test
        fun `14자리 타임스탬프 · 반복 마이그레이션(R__)은 통과`(
            @TempDir dir: Path,
        ) {
            dir.resolve("V20261210120000__add_foo.sql").writeText("SELECT 1;")
            dir.resolve("R__refresh_view.sql").writeText("SELECT 1;")

            assertEquals(emptyList(), ConventionFiles.migrationNameViolations(dir))
        }
    }

    @Nested
    inner class F2Config {
        @Test
        fun `kit 설정 파일에 비밀값 리터럴이 없고 ddl-auto 는 validate 다`() = assertEquals(emptyList(), ConventionFiles.configViolations(resources))

        @Test
        fun `비밀값 리터럴 · ddl-auto update 는 위반`(
            @TempDir dir: Path,
        ) {
            dir.resolve("application.yml").writeText(
                """
                spring:
                  datasource:
                    password: secret123
                  jpa:
                    hibernate:
                      ddl-auto: update
                """.trimIndent(),
            )
            dir.resolve("application-prod.yaml").writeText(
                "jwt-secret: abc\nexternal:\n  api-key: k-123\n  token: t-1\n" +
                    "jwt:\n  signing-key: s-1\n  private-key: p-1\noauth:\n  client_key: c-1\n  access-key: a-1\n" +
                    "inline:\n  secret-key: |\n    -----BEGIN PRIVATE KEY-----\nlegacy:\n  password: optional:hunter2\n",
            )

            val violations = ConventionFiles.configViolations(dir)

            listOf(
                "password",
                "ddl-auto",
                "jwt-secret",
                "api-key",
                "token",
                "signing-key",
                "private-key",
                "client_key",
                "access-key",
                "secret-key",
            ).forEach { key ->
                assertTrue(violations.any { it.contains(key) }, "$key 를 못 잡았다: $violations")
            }
            assertTrue(
                violations.count {
                    it.contains("application-prod.yaml") && it.contains("password")
                } == 1,
                "optional: 값은 리소스 위치가 아니다: $violations",
            )
            assertTrue(violations.any { it.contains("application.yml") } && violations.any { it.contains("application-prod.yaml") })
        }

        @Test
        fun `환경 변수 참조 · validate · none · 비밀값 아닌 키 · 참거짓과 숫자 값 · 키 파일 위치 · application 아닌 파일은 통과`(
            @TempDir dir: Path,
        ) {
            dir.resolve("application.yml").writeText(
                """
                spring:
                  datasource:
                    password: ${'$'}{DB_PASSWORD}
                  jpa:
                    hibernate:
                      ddl-auto: validate
                  ssl:
                    bundle:
                      pem:
                        web:
                          keystore:
                            private-key: file:/etc/ssl/server.key
                session:
                  token-ttl: 30m
                  keep-secret: true
                  rotate-token: false
                  refresh-token: 3600
                db:
                  primary-key: article_id
                server:
                  ssl:
                    certificate-private-key: classpath:server.key
                """.trimIndent(),
            )
            dir.resolve("application-test.yml").writeText("spring:\n  jpa:\n    hibernate:\n      ddl-auto: none\n")
            dir.resolve("other.yml").writeText("password: not-scanned\n")

            assertEquals(emptyList(), ConventionFiles.configViolations(dir))
        }
    }

    @Nested
    inner class F3HttpCoverage {
        @Test
        fun `kit 엔드포인트마다 http 요청이 있다`() = assertEquals(emptyList(), ConventionFiles.httpCoverageViolations(openapi, http))

        @Test
        fun `요청이 없는 경로 · 메서드는 위반 — 앞부분만 같은 경로로 통과시키지 않는다`(
            @TempDir dir: Path,
        ) {
            val spec = dir.resolve("openapi.json")
            spec.writeText("""{"paths":{"/api/foo":{"post":{}},"/api/foo/{id}":{"get":{},"delete":{}}}}""")
            val httpDir = Files.createDirectory(dir.resolve("http"))
            httpDir.resolve("foo.http").writeText(
                """
                ### 조회
                GET http://localhost:8080/api/foo/1

                ### 다른 경로(앞부분만 /api/foo 와 같다)
                POST http://localhost:8080/api/foo/1/publish
                """.trimIndent(),
            )

            val violations = ConventionFiles.httpCoverageViolations(spec, httpDir)

            assertTrue(violations.any { it.contains("POST /api/foo") && !it.contains("{id}") }, "POST /api/foo 를 못 잡았다: $violations")
            assertTrue(violations.any { it.contains("DELETE /api/foo/{id}") }, "DELETE /api/foo/{id} 를 못 잡았다: $violations")
            assertEquals(2, violations.size, "GET /api/foo/{id} 는 요청이 있다: $violations")
        }

        @Test
        fun `경로 변수 · 쿼리 문자열이 있어도 맞으면 통과`(
            @TempDir dir: Path,
        ) {
            val spec = dir.resolve("openapi.json")
            spec.writeText("""{"paths":{"/api/foo":{"get":{}},"/api/foo/{id}/publish":{"post":{}}}}""")
            val httpDir = Files.createDirectory(dir.resolve("http"))
            httpDir.resolve("foo.http").writeText(
                "GET http://localhost:8080/api/foo?page=1\n\n###\nPOST http://localhost:8080/api/foo/42/publish\n",
            )

            assertEquals(emptyList(), ConventionFiles.httpCoverageViolations(spec, httpDir))
        }

        @Test
        fun `엔드포인트가 0개면 http 폴더가 없어도 통과 — 예시 도메인을 지우고 git rm 으로 폴더까지 사라진 경우`(
            @TempDir dir: Path,
        ) {
            val spec = dir.resolve("openapi.json")
            spec.writeText("""{"openapi":"3.1.0","paths":{}}""")

            assertEquals(emptyList(), ConventionFiles.httpCoverageViolations(spec, dir.resolve("http")))
        }

        @Test
        fun `엔드포인트가 있는데 http 폴더가 없으면 통과시키지 않는다`(
            @TempDir dir: Path,
        ) {
            val spec = dir.resolve("openapi.json")
            spec.writeText("""{"paths":{"/api/foo":{"get":{}}}}""")

            val outcome = runCatching { ConventionFiles.httpCoverageViolations(spec, dir.resolve("http")) }

            assertTrue(outcome.isFailure || outcome.getOrThrow().isNotEmpty(), "http 폴더 없이 통과했다: $outcome")
        }
    }

    @Nested
    inner class F4NoH2 {
        @Test
        fun `테스트 클래스패스에 H2 가 없다 — 쿼리 테스트는 운영과 같은 MySQL(Testcontainers)로`() {
            assertFailsWith<ClassNotFoundException> { Class.forName("org.h2.Driver") }
        }
    }

    @Nested
    inner class F5EnumAsRef {
        @Test
        fun `kit 계약에 인라인 enum 이 없다`() = assertEquals(emptyList(), ConventionFiles.inlineEnumViolations(openapi))

        @Test
        fun `속성 · 배열 항목의 인라인 enum 은 위반`(
            @TempDir dir: Path,
        ) {
            val spec = dir.resolve("openapi.json")
            spec.writeText(
                """
                {"components":{"schemas":{"FooResponse":{"type":"object","properties":{
                  "status":{"type":"string","enum":["ON","OFF"]},
                  "tags":{"type":"array","items":{"type":"string","enum":["A","B"]}}
                }}}}}
                """.trimIndent(),
            )

            val violations = ConventionFiles.inlineEnumViolations(spec)

            assertTrue(violations.any { it.contains("FooResponse.status") }, "status 를 못 잡았다: $violations")
            assertTrue(violations.any { it.contains("FooResponse.tags") }, "tags 를 못 잡았다: $violations")
        }

        @Test
        fun `ref 와 이름 있는 enum 스키마는 통과`(
            @TempDir dir: Path,
        ) {
            val spec = dir.resolve("openapi.json")
            spec.writeText(
                """
                {"components":{"schemas":{
                  "FooStatus":{"type":"string","enum":["ON","OFF"]},
                  "FooResponse":{"type":"object","properties":{
                    "status":{"${'$'}ref":"#/components/schemas/FooStatus"},
                    "tags":{"type":"array","items":{"${'$'}ref":"#/components/schemas/FooStatus"}},
                    "maybe":{"oneOf":[{"${'$'}ref":"#/components/schemas/FooStatus"},{"type":"null"}]}
                  }}
                }}}
                """.trimIndent(),
            )

            assertEquals(emptyList(), ConventionFiles.inlineEnumViolations(spec))
        }
    }

    @Nested
    inner class F6TableShape {
        @Test
        fun `kit 마이그레이션의 테이블은 엔진 · 문자셋 · 콜레이션 · COMMENT 를 적는다`() =
            assertEquals(emptyList(), ConventionFiles.tableShapeViolations(migrations))

        private val good =
            """
            CREATE TABLE foo (
                foo_id BIGINT      NOT NULL AUTO_INCREMENT COMMENT '푸 ID',
                status VARCHAR(20) NOT NULL COMMENT '상태: ON(켜짐, 기본) | OFF(꺼짐)',
                PRIMARY KEY (foo_id),
                UNIQUE KEY uk_foo_status (status),
                KEY idx_foo_status (status),
                CONSTRAINT fk_foo_bar FOREIGN KEY (foo_id) REFERENCES bar (bar_id)
            ) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '푸. 괄호(와 쉼표, 가 든 설명)';
            """.trimIndent()

        @Test
        fun `SQL 주석 · 백슬래시 이스케이프 따옴표 · 따옴표 안의 -- 가 있어도 정상 마이그레이션은 통과`(
            @TempDir dir: Path,
        ) {
            // 경우마다 파일을 따로 둔다 — 한 파일에 섞으면 짝이 안 맞는 따옴표 둘이 서로 상쇄돼 우연히 통과한다
            val idLine = "foo_id BIGINT NOT NULL AUTO_INCREMENT COMMENT '푸 ID',"
            val cases =
                mapOf(
                    "line_comment_in_body" to "-- don't reorder: 본문 안 줄 주석\n    $idLine",
                    "block_comment_in_body" to "/* block 'comment', with comma */\n    $idLine",
                    "escaped_quote" to "foo_id BIGINT NOT NULL AUTO_INCREMENT COMMENT 'it\\'s the id',",
                    "dashes_inside_quotes" to "foo_id BIGINT NOT NULL AUTO_INCREMENT COMMENT '범위 -- 끝(don)',",
                    "hash_comment_in_body" to "# don't reorder: MySQL # 줄 주석\n    $idLine",
                    "hash_inside_quotes" to "foo_id BIGINT NOT NULL AUTO_INCREMENT COMMENT '순번 #1, 처음 행',",
                )
            val results =
                cases.map { (name, column) ->
                    val caseDir = Files.createDirectory(dir.resolve(name))
                    caseDir.resolve("V20261210120000__$name.sql").writeText(
                        "-- foo's table: 테이블 앞 주석\nCREATE TABLE foo (\n    $column\n    PRIMARY KEY (foo_id)\n" +
                            ") ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '푸';\n",
                    )
                    name to runCatching { ConventionFiles.tableShapeViolations(caseDir) }.getOrElse { listOf("예외: $it") }
                }

            assertEquals(cases.keys.associateWith { emptyList<String>() }, results.toMap())
        }

        @Test
        fun `주석 처리된 CREATE TABLE 은 검사 대상이 아니다`(
            @TempDir dir: Path,
        ) {
            dir.resolve("V20261210120000__commented_out.sql").writeText(
                "-- CREATE TABLE old (x INT);\n/* CREATE TABLE older (y INT); */\n# CREATE TABLE oldest (z INT);\n$good\n",
            )

            assertEquals(emptyList(), ConventionFiles.tableShapeViolations(dir))
        }

        @Test
        fun `넷 다 있고 키 · 제약 줄에는 COMMENT 가 없어도 통과`(
            @TempDir dir: Path,
        ) {
            dir.resolve("V20261210120000__create_foo.sql").writeText(good)

            assertEquals(emptyList(), ConventionFiles.tableShapeViolations(dir))
        }

        @Test
        fun `ALTER 의 컬럼 정의(ADD · ADD COLUMN · MODIFY · CHANGE)에 COMMENT 가 있고 키 · 제약 · 삭제 · 이름 변경은 COMMENT 없이 통과`(
            @TempDir dir: Path,
        ) {
            dir.resolve("V20261210130000__alter_foo.sql").writeText(
                """
                ALTER TABLE foo ADD COLUMN memo TEXT NULL COMMENT '메모';
                ALTER TABLE foo ADD note VARCHAR(20) NULL COMMENT '비고, 짧게';
                ALTER TABLE foo MODIFY COLUMN memo VARCHAR(100) NULL COMMENT '메모(100자)';
                alter table foo change column note remark varchar(20) null comment '비고';
                ALTER TABLE foo ADD INDEX idx_foo_memo (memo), ADD UNIQUE KEY uk_foo_remark (remark);
                ALTER TABLE foo ADD CONSTRAINT fk_foo_bar FOREIGN KEY (foo_id) REFERENCES bar (bar_id);
                ALTER TABLE foo DROP COLUMN memo, RENAME COLUMN remark TO memo2;
                """.trimIndent(),
            )

            assertEquals(emptyList(), ConventionFiles.tableShapeViolations(dir))
        }

        @Test
        fun `ALTER 의 컬럼 정의에 COMMENT 가 없으면 위반 — 한 문의 두 번째 절까지`(
            @TempDir dir: Path,
        ) {
            val cases =
                mapOf(
                    "add_column" to ("ALTER TABLE foo ADD COLUMN memo TEXT NULL;" to "memo"),
                    "add_bare" to ("ALTER TABLE foo ADD note VARCHAR(20) NULL;" to "note"),
                    "modify" to ("ALTER TABLE foo MODIFY COLUMN memo VARCHAR(100) NULL;" to "memo"),
                    "change" to ("ALTER TABLE foo CHANGE COLUMN note remark VARCHAR(20) NULL;" to "remark"),
                    "second_clause" to ("ALTER TABLE foo ADD COLUMN alpha INT NULL COMMENT '알파', ADD COLUMN beta INT NULL;" to "beta"),
                )
            val results =
                cases.map { (name, case) ->
                    val caseDir = Files.createDirectory(dir.resolve(name))
                    caseDir.resolve("V20261210130000__$name.sql").writeText(case.first + "\n")
                    Triple(name, case.second, ConventionFiles.tableShapeViolations(caseDir))
                }

            results.forEach { (name, column, violations) ->
                assertTrue(
                    violations.size == 1 && violations[0].contains(name) && violations[0].contains(column),
                    "$name: 컬럼 $column 하나만 보고돼야 한다: $violations",
                )
            }
        }

        @Test
        fun `엔진 · 문자셋 · 콜레이션 · 테이블 COMMENT 가 하나라도 빠지면 위반`(
            @TempDir dir: Path,
        ) {
            val cases =
                mapOf(
                    "no_engine" to good.replace("ENGINE = InnoDB ", ""),
                    "no_charset" to good.replace("DEFAULT CHARSET = utf8mb4 ", ""),
                    "no_collate" to good.replace("COLLATE = utf8mb4_0900_ai_ci ", ""),
                    "no_table_comment" to good.replace(" COMMENT = '푸. 괄호(와 쉼표, 가 든 설명)'", ""),
                    "lowercase_no_collate" to good.replace("COLLATE = utf8mb4_0900_ai_ci ", "").lowercase(),
                )
            cases.forEach { (name, sql) -> dir.resolve("V20261210120000__$name.sql").writeText(sql) }

            val violations = ConventionFiles.tableShapeViolations(dir)

            cases.keys.forEach { name -> assertTrue(violations.any { it.contains(name) }, "$name 을 못 잡았다: $violations") }
        }

        @Test
        fun `COMMENT 없는 컬럼은 위반`(
            @TempDir dir: Path,
        ) {
            dir.resolve("V20261210120000__no_column_comment.sql").writeText(good.replace(" COMMENT '푸 ID'", ""))

            val violations = ConventionFiles.tableShapeViolations(dir)

            assertTrue(violations.any { it.contains("no_column_comment") && it.contains("foo_id") }, "foo_id 를 못 잡았다: $violations")
        }

        @Test
        fun `한 파일의 두 번째 테이블만 어겨도 그 테이블 이름으로 보고`(
            @TempDir dir: Path,
        ) {
            val second = good.replace("foo", "baz").replace("COLLATE = utf8mb4_0900_ai_ci ", "")
            dir.resolve("V20261210120000__two_tables.sql").writeText(good + "\n\n" + second)

            val violations = ConventionFiles.tableShapeViolations(dir)

            assertTrue(violations.any { it.contains("two_tables") && it.contains("baz") }, "baz 를 못 잡았다: $violations")
            assertEquals(1, violations.size, "foo 는 지켰다: $violations")
        }
    }
}
