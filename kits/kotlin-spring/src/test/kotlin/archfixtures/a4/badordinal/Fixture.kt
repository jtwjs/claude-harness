package archfixtures.a4.badordinal

import jakarta.persistence.Entity
import jakarta.persistence.EnumType
import jakarta.persistence.Enumerated
import jakarta.persistence.Id

enum class FooStatus { ON, OFF }

@Entity
class FooEntity(
    @Id val fooId: Long,
) {
    @Enumerated(EnumType.ORDINAL)
    var status: FooStatus = FooStatus.ON
}
