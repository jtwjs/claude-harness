package dev.stackkits.app.article

import dev.stackkits.app.article.domain.ArticleState
import dev.stackkits.app.article.domain.ArticleStatus
import dev.stackkits.app.common.DomainException
import jakarta.persistence.Column
import jakarta.persistence.Entity
import jakarta.persistence.EnumType
import jakarta.persistence.Enumerated
import jakarta.persistence.GeneratedValue
import jakarta.persistence.GenerationType
import jakarta.persistence.Id
import jakarta.persistence.Table
import org.springframework.http.HttpStatus
import java.time.Instant

@Entity
@Table(name = "article")
class Article(
    @Column(nullable = false, length = 200)
    var title: String,
    @Column(nullable = false, columnDefinition = "TEXT")
    var body: String,
) {
    // 저장 전에는 PK 가 없다 — 엔티티의 ? 는 이 JPA 사정뿐이다. DTO 로 옮길 때 한 번 푼다.
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    val id: Long? = null

    @Enumerated(EnumType.STRING) // ORDINAL 은 enum 순서가 바뀌면 기존 행이 조용히 틀어진다
    @Column(nullable = false, length = 20)
    var status: ArticleStatus = ArticleStatus.DRAFT
        protected set

    var publishedAt: Instant? = null
        protected set

    @Column(nullable = false)
    val createdAt: Instant = Instant.now()

    fun toState() = ArticleState(status, publishedAt)

    // 판정은 domain.decide 가 한다. 엔티티는 받아들여진 다음 상태를 옮겨 담기만 한다
    fun moveTo(next: ArticleState) {
        status = next.status
        publishedAt = next.publishedAt
    }
}

class IllegalTransitionException(
    from: ArticleStatus,
    to: ArticleStatus,
) : DomainException(HttpStatus.CONFLICT, "article cannot move from $from to $to")
