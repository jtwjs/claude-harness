package archfixtures.a4.badmissing

import jakarta.persistence.Entity
import jakarta.persistence.Id

enum class FooStatus { ON, OFF }

@Entity
class FooEntity(
    @Id val fooId: Long,
) {
    var status: FooStatus = FooStatus.ON
}
