package archfixtures.a3.good

import jakarta.persistence.Entity
import jakarta.persistence.Id

@Entity
class FooEntity(
    @Id val fooId: Long,
    var name: String,
)
