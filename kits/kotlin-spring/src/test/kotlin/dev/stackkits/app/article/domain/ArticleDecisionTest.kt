package dev.stackkits.app.article.domain

import org.junit.jupiter.api.Test
import java.time.Instant
import kotlin.test.assertEquals

// 목 0개 — decide 는 입력만 보고 결과를 낸다
class ArticleDecisionTest {
    private val now = Instant.parse("2026-01-01T00:00:00Z")

    @Test
    fun `초안은 발행이 받아들여지고 발행 시각이 찍힌다`() {
        val decision = decide(ArticleState(ArticleStatus.DRAFT, publishedAt = null), now)

        assertEquals(Decision.Accepted(ArticleState(ArticleStatus.PUBLISHED, publishedAt = now)), decision)
    }

    @Test
    fun `이미 발행된 기사는 다시 발행할 수 없다`() {
        val published = ArticleState(ArticleStatus.PUBLISHED, publishedAt = now)

        assertEquals(Decision.Rejected(ArticleStatus.PUBLISHED, ArticleStatus.PUBLISHED), decide(published, now.plusSeconds(60)))
    }
}
