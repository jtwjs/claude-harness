package dev.stackkits.app

import tools.jackson.databind.JsonNode
import tools.jackson.databind.json.JsonMapper
import java.nio.file.Files
import java.nio.file.Path
import kotlin.io.path.extension
import kotlin.io.path.isDirectory
import kotlin.io.path.name
import kotlin.io.path.readLines
import kotlin.io.path.readText

// 하네스 백엔드 팩 규칙 중 파일로 판정되는 것(F1 · F2 · F3 · F5 · F6). 함수마다 위반 문구 목록을 돌려준다 — 비면 통과.
// 경로가 틀려 아무것도 안 읽고 초록이 되지 않게, 없는 폴더 · 파일은 실패로 둔다.
object ConventionFiles {
    private val json = JsonMapper.builder().build()

    // F1 마이그레이션 버전은 타임스탬프 — 순번은 브랜치 둘이 같은 번호를 집어 충돌한다
    private val versioned = Regex("""V\d{14}__.+\.sql""")
    private val repeatable = Regex("""R__.+\.sql""")

    fun migrationNameViolations(dir: Path): List<String> =
        sqlFiles(dir)
            .filterNot { versioned.matches(it.name) || repeatable.matches(it.name) }
            .map { "${it.name}: 마이그레이션 이름은 V<14자리 타임스탬프>__<의도>.sql" }

    // F2 설정 파일에 비밀값 리터럴 금지 · ddl-auto 는 validate/none — 스키마 변경은 마이그레이션으로만
    private val yamlEntry = Regex("""^\s*(?:-\s+)?([\w.\-]+)\s*:\s*(.*)$""")
    private val secretKey = Regex("""(password|secret|token|(api|private|signing|secret|access|client)[-_]?key)$""")

    // 참거짓 · 숫자 · 리소스 위치(classpath: · file:)는 비밀값 자체가 아니다(keep-secret: true · private-key: classpath:server.key)
    private val plainValue = Regex("""^(true|false|-?\d+(\.\d+)?|(classpath|file):.*)$""", RegexOption.IGNORE_CASE)
    private val envRef = Regex("""^\$\{.+}$""")

    fun configViolations(resourcesDir: Path): List<String> {
        require(resourcesDir.isDirectory()) { "$resourcesDir 가 없다" }
        val files =
            Files.list(resourcesDir).use { s ->
                s.filter { Regex("""application.*\.ya?ml""").matches(it.name) }.sorted().toList()
            }
        return files.flatMap { file ->
            file.readLines().mapNotNull { line ->
                val (rawKey, rawValue) = yamlEntry.find(line)?.destructured ?: return@mapNotNull null
                val key = rawKey.substringAfterLast('.').lowercase()
                val value = rawValue.substringBefore(" #").trim().trim('"', '\'')
                when {
                    value.isEmpty() -> {
                        null
                    }

                    secretKey.containsMatchIn(key) && !envRef.matches(value) && !plainValue.matches(value) -> {
                        "${file.name}: $rawKey 는 환경 변수 참조(\${...})만 쓴다"
                    }

                    key == "ddl-auto" && value !in setOf("validate", "none") -> {
                        "${file.name}: $rawKey 는 validate 또는 none — 스키마 변경은 마이그레이션으로만"
                    }

                    else -> {
                        null
                    }
                }
            }
        }
    }

    // F3 엔드포인트마다 http/*.http 에 손 확인 요청이 하나 이상
    private val httpMethods = setOf("get", "post", "put", "patch", "delete", "head", "options", "trace")
    private val requestLine = Regex("""^(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS|TRACE)\s+(\S+)""")

    fun httpCoverageViolations(
        openapi: Path,
        httpDir: Path,
    ): List<String> {
        val endpoints =
            readJson(openapi).path("paths").properties().flatMap { (path, item) ->
                item
                    .properties()
                    .map { it.key }
                    .filter { it in httpMethods }
                    .map { it.uppercase() to path }
            }
        // 예시 도메인을 지워 엔드포인트가 0개면 http/ 폴더가 없어도 된다
        if (endpoints.isEmpty()) return emptyList()
        require(httpDir.isDirectory()) { "$httpDir 가 없다" }
        val requests =
            Files.walk(httpDir).use { s -> s.filter { it.extension == "http" }.toList() }.flatMap { file ->
                file.readLines().mapNotNull { line ->
                    requestLine.find(line.trim())?.destructured?.let { (method, url) -> method to pathOf(url) }
                }
            }
        return endpoints
            .filterNot { (method, path) -> requests.any { (m, p) -> m == method && pathPattern(path).matches(p) } }
            .map { (method, path) -> "$method $path: http/*.http 에 맞는 요청 줄이 없다" }
    }

    // http://host:8080/api/foo/1?x=1 · {{host}}/api/foo/1 → /api/foo/1
    private fun pathOf(url: String): String =
        url
            .replaceFirst(Regex("""^[a-zA-Z]+://[^/]+"""), "")
            .replaceFirst(Regex("""^\{\{[^}]+}}"""), "")
            .substringBefore('?')
            .substringBefore('#')

    // /api/foo/{id} → /api/foo/[^/]+ (경로 변수 자리는 아무 조각 하나와 맞는다, 전체 일치)
    private fun pathPattern(path: String): Regex =
        Regex(
            path.split('/').joinToString("/") { seg ->
                if (seg.startsWith('{') && seg.endsWith('}')) "[^/]+" else Regex.escape(seg)
            },
        )

    // F5 enum 은 이름 있는 스키마($ref)로만 — 인라인이면 생성 타입이 필드마다 다른 이름 없는 유니온이 된다
    fun inlineEnumViolations(openapi: Path): List<String> =
        readJson(openapi).path("components").path("schemas").properties().flatMap { (schema, node) ->
            node
                .path("properties")
                .properties()
                .filter { (_, prop) -> hasInlineEnum(prop) }
                .map { (prop, _) -> "$schema.$prop: 인라인 enum — 이름 있는 스키마(\$ref)로" }
        }

    private fun hasInlineEnum(node: JsonNode): Boolean =
        when {
            node.isObject -> node.has("enum") || node.properties().any { (_, child) -> hasInlineEnum(child) }
            node.isArray -> node.any { hasInlineEnum(it) }
            else -> false
        }

    // F6 CREATE TABLE 마다 ENGINE · CHARSET · COLLATE · 테이블 COMMENT, 컬럼마다 COMMENT — 콜레이션이 섞이면 조인이 깨진다.
    // ALTER TABLE 의 컬럼 정의 절(ADD [COLUMN] · MODIFY [COLUMN] · CHANGE [COLUMN] old new)에도 COMMENT 를 요구한다
    private val createTable = Regex("""CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?`?([\w.]+)`?\s*\(""", RegexOption.IGNORE_CASE)
    private val keyLine = setOf("PRIMARY", "UNIQUE", "KEY", "INDEX", "CONSTRAINT", "FOREIGN", "FULLTEXT", "SPATIAL", "CHECK")
    private val tableOptions =
        listOf(
            "ENGINE" to """\bENGINE\b""",
            "CHARSET" to """\b(CHARSET|CHARACTER\s+SET)\b""",
            "COLLATE" to """\bCOLLATE\b""",
            "COMMENT" to """\bCOMMENT\b""",
        ).map { (name, re) -> name to Regex(re, RegexOption.IGNORE_CASE) }
    private val comment = Regex("""\bCOMMENT\b""", RegexOption.IGNORE_CASE)
    private val alterTable = Regex("""ALTER\s+TABLE\s+`?([\w.]+)`?""", RegexOption.IGNORE_CASE)
    private val whitespace = Regex("""\s+""")

    fun tableShapeViolations(migrationDir: Path): List<String> =
        sqlFiles(migrationDir).flatMap { file ->
            val sql = stripCommentsAndLiterals(file.readText())
            createTable.findAll(sql).flatMap { match ->
                val table = match.groupValues[1]
                val open = match.range.last
                val close = closingParen(sql, open)
                val body = sql.substring(open + 1, close)
                val tail = sql.substring(close + 1, statementEnd(sql, close))
                val missing = tableOptions.filterNot { (_, re) -> re.containsMatchIn(tail) }.map { it.first }
                val tableViolation =
                    if (missing.isEmpty()) emptyList() else listOf("${file.name}: 테이블 $table — 빠짐: ${missing.joinToString()}")
                val columnViolations =
                    splitTopLevel(body)
                        .map { it.trim() }
                        .filter { it.isNotEmpty() && it.split(Regex("""\s+""")).first().uppercase() !in keyLine }
                        .filterNot { comment.containsMatchIn(it) }
                        .map { col -> "${file.name}: 테이블 $table 컬럼 ${col.split(Regex("""\s+""")).first().trim('`')} — COMMENT 없음" }
                tableViolation + columnViolations
            } +
                alterTable.findAll(sql).flatMap { match ->
                    val table = match.groupValues[1]
                    val clauses = splitTopLevel(sql.substring(match.range.last + 1, statementEnd(sql, match.range.last)))
                    clauses
                        .filterNot { comment.containsMatchIn(it) }
                        .mapNotNull { alteredColumn(it) }
                        .map { col -> "${file.name}: 테이블 $table 컬럼 $col — COMMENT 없음" }
                }
        }

    // 컬럼 정의 절이면 컬럼 이름(CHANGE 는 새 이름), 아니면(키 · 제약 · DROP · RENAME …) null
    private fun alteredColumn(clause: String): String? {
        val words = clause.trim().split(whitespace)
        val upper = words.map { it.uppercase() }

        fun nameAt(i: Int) = words.getOrNull(i)?.trim('`')
        val skipColumn = if (upper.getOrNull(1) == "COLUMN") 2 else 1
        return when (upper.firstOrNull()) {
            "ADD" -> if (upper.getOrNull(1) in keyLine || words.getOrNull(1)?.startsWith("(") == true) null else nameAt(skipColumn)
            "MODIFY" -> nameAt(skipColumn)
            "CHANGE" -> nameAt(skipColumn + 1)
            else -> null
        }
    }

    // 따옴표 밖의 주석(-- · # · /* */)을 지우고 문자열 리터럴은 빈 '' 로 줄인다 — 리터럴 안의 괄호 · 쉼표 · -- · \' · '' 가 구조 판정에 섞이지 않게
    private fun stripCommentsAndLiterals(sql: String): String {
        val out = StringBuilder()
        var i = 0
        while (i < sql.length) {
            val c = sql[i]
            when {
                c == '\'' || c == '"' -> {
                    i++
                    while (i < sql.length) {
                        when {
                            sql[i] == '\\' -> i += 2
                            sql[i] == c && sql.getOrNull(i + 1) == c -> i += 2
                            sql[i] == c -> break
                            else -> i++
                        }
                    }
                    out.append(c).append(c)
                    i++
                }

                sql.startsWith("--", i) || c == '#' -> { // MySQL 은 # 도 줄 주석
                    i = sql.indexOf('\n', i).takeIf { it >= 0 } ?: sql.length
                }

                sql.startsWith("/*", i) -> {
                    i = sql.indexOf("*/", i + 2).takeIf { it >= 0 }?.plus(2) ?: sql.length
                    out.append(' ')
                }

                else -> {
                    out.append(c)
                    i++
                }
            }
        }
        return out.toString()
    }

    // 따옴표 안의 괄호 · 쉼표 · 세미콜론은 세지 않는다(COMMENT '상태: ON(켜짐, 기본)')
    private fun closingParen(
        sql: String,
        open: Int,
    ): Int {
        var depth = 0
        var quoted = false
        for (i in open until sql.length) {
            when (sql[i]) {
                '\'' -> quoted = !quoted
                '(' -> if (!quoted) depth++
                ')' -> if (!quoted && --depth == 0) return i
            }
        }
        error("CREATE TABLE 괄호가 닫히지 않았다")
    }

    private fun statementEnd(
        sql: String,
        from: Int,
    ): Int {
        var quoted = false
        for (i in from until sql.length) {
            when (sql[i]) {
                '\'' -> quoted = !quoted
                ';' -> if (!quoted) return i
            }
        }
        return sql.length
    }

    private fun splitTopLevel(body: String): List<String> {
        val parts = mutableListOf<String>()
        var depth = 0
        var quoted = false
        var start = 0
        body.forEachIndexed { i, c ->
            when (c) {
                '\'' -> {
                    quoted = !quoted
                }

                '(' -> {
                    if (!quoted) depth++
                }

                ')' -> {
                    if (!quoted) depth--
                }

                ',' -> {
                    if (!quoted && depth == 0) {
                        parts += body.substring(start, i)
                        start = i + 1
                    }
                }
            }
        }
        parts += body.substring(start)
        return parts
    }

    private fun sqlFiles(dir: Path): List<Path> {
        require(dir.isDirectory()) { "$dir 가 없다" }
        return Files.walk(dir).use { s -> s.filter { it.extension == "sql" }.sorted().toList() }
    }

    private fun readJson(path: Path): JsonNode = json.readTree(path.readText())
}
