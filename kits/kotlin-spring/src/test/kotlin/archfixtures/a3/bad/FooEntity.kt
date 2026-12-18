package archfixtures.a3.bad

import jakarta.persistence.Entity
import jakarta.persistence.Id

@Entity
data class FooEntity(
    @Id val fooId: Long,
    val name: String,
)
