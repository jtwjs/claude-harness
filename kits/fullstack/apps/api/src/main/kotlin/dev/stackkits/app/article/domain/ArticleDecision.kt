package dev.stackkits.app.article.domain

import java.time.Instant

// 규칙 계산(함수형 코어). Spring · JPA 를 import 하지 않는다 — ArchitectureTest.domainIsPure 가 막는다.
// 서비스(껍질)가 엔티티를 ArticleState 로 읽어 decide 에 넘기고, Accepted 일 때만 엔티티에 옮긴다.

enum class ArticleStatus {
    DRAFT,
    PUBLISHED,
    ;

    // 허용 전이표. 여기 없는 전이는 Rejected.
    fun canMoveTo(next: ArticleStatus): Boolean =
        when (this) {
            DRAFT -> next == PUBLISHED
            PUBLISHED -> false
        }
}

data class ArticleState(
    val status: ArticleStatus,
    val publishedAt: Instant?,
)

sealed interface Decision {
    data class Accepted(
        val next: ArticleState,
    ) : Decision

    data class Rejected(
        val from: ArticleStatus,
        val to: ArticleStatus,
    ) : Decision
}

// 발행 판정. 현재 시각은 인자로 받는다(Clock 은 서비스가 쥔다) — 같은 입력이면 늘 같은 결과
fun decide(
    current: ArticleState,
    now: Instant,
): Decision =
    if (current.status.canMoveTo(ArticleStatus.PUBLISHED)) {
        Decision.Accepted(current.copy(status = ArticleStatus.PUBLISHED, publishedAt = now))
    } else {
        Decision.Rejected(from = current.status, to = ArticleStatus.PUBLISHED)
    }
