package archfixtures.a4.badcollection

import jakarta.persistence.ElementCollection
import jakarta.persistence.Entity
import jakarta.persistence.Id

enum class FooRole { ADMIN, MEMBER }

// 컬렉션의 원소 enum 도 기본은 ORDINAL 이다 — @Enumerated(STRING) 이 없으면 위반
@Entity
class FooEntity(
    @Id val fooId: Long,
) {
    @ElementCollection
    var roles: MutableSet<FooRole> = mutableSetOf()
}
