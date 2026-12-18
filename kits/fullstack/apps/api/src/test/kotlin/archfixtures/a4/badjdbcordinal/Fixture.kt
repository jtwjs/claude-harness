package archfixtures.a4.badjdbcordinal

import jakarta.persistence.Entity
import jakarta.persistence.EnumType
import jakarta.persistence.Enumerated
import jakarta.persistence.Id
import org.hibernate.annotations.JdbcTypeCode
import org.hibernate.type.SqlTypes

enum class FooStatus { ON, OFF }

// ORDINAL 을 숫자 타입 코드와 함께 적어도 위반이다
@Entity
class FooEntity(
    @Id val fooId: Long,
) {
    @Enumerated(EnumType.ORDINAL)
    @JdbcTypeCode(SqlTypes.TINYINT)
    var level: FooStatus = FooStatus.ON
}
