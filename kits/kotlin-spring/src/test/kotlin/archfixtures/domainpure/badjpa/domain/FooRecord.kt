package archfixtures.domainpure.badjpa.domain

import jakarta.persistence.Entity
import jakarta.persistence.Id

@Entity
class FooRecord(
    @Id val fooId: Long,
)
