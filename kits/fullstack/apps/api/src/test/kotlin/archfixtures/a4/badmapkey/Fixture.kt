package archfixtures.a4.badmapkey

import jakarta.persistence.ElementCollection
import jakarta.persistence.Entity
import jakarta.persistence.Id

enum class FooRole { ADMIN, MEMBER }

// 맵 키 enum 도 기본은 ORDINAL 이다 — @MapKeyEnumerated(STRING) 이 없으면 위반
@Entity
class FooEntity(
    @Id val fooId: Long,
) {
    @ElementCollection
    var labels: MutableMap<FooRole, String> = mutableMapOf()
}
