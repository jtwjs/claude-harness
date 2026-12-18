package archfixtures.a4.badjdbcstring

import jakarta.persistence.Entity
import jakarta.persistence.EnumType
import jakarta.persistence.Enumerated
import jakarta.persistence.Id
import org.hibernate.annotations.JdbcTypeCode
import org.hibernate.type.SqlTypes

enum class FooStatus { ON, OFF }

// 숫자 타입 코드가 STRING 을 이긴다 — 순서 번호가 저장되므로 STRING 을 같이 달아도 위반
@Entity
class FooEntity(
    @Id val fooId: Long,
) {
    @Enumerated(EnumType.STRING)
    @JdbcTypeCode(SqlTypes.SMALLINT)
    var grade: FooStatus = FooStatus.ON
}
