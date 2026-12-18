package archfixtures.a4.badjdbcsmallint

import jakarta.persistence.Entity
import jakarta.persistence.Id
import org.hibernate.annotations.JdbcTypeCode
import org.hibernate.type.SqlTypes

enum class FooStatus { ON, OFF }

// 숫자 타입 코드면 Hibernate 는 순서 번호를 저장한다 — @Enumerated(STRING) 이 없으면 위반
@Entity
class FooEntity(
    @Id val fooId: Long,
) {
    @JdbcTypeCode(SqlTypes.SMALLINT)
    var status: FooStatus = FooStatus.ON
}
