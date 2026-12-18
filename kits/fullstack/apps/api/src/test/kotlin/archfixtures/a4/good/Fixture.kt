package archfixtures.a4.good

import jakarta.persistence.AttributeConverter
import jakarta.persistence.Convert
import jakarta.persistence.ElementCollection
import jakarta.persistence.Entity
import jakarta.persistence.EnumType
import jakarta.persistence.Enumerated
import jakarta.persistence.Id
import jakarta.persistence.MapKeyEnumerated
import jakarta.persistence.Transient
import org.hibernate.annotations.JdbcTypeCode
import org.hibernate.type.SqlTypes

enum class FooStatus { ON, OFF }

// 코드 값으로 저장하는 변환기 — 이름 저장과 같은 목적이라 위반이 아니다
class FooStatusConverter : AttributeConverter<FooStatus, String> {
    override fun convertToDatabaseColumn(attribute: FooStatus): String = attribute.name.take(1)

    override fun convertToEntityAttribute(dbData: String): FooStatus = FooStatus.entries.first { it.name.startsWith(dbData) }
}

// 본문 속성 · 생성자 속성 둘 다 — 실제 엔티티는 둘 중 어디에나 enum 을 둔다
@Entity
class FooEntity(
    @Id val fooId: Long,
    @Enumerated(EnumType.STRING)
    val initial: FooStatus,
) {
    @Enumerated(EnumType.STRING)
    var status: FooStatus = FooStatus.ON

    @Convert(converter = FooStatusConverter::class)
    var coded: FooStatus = FooStatus.ON

    // 저장하지 않는 필드
    @Transient
    var cached: FooStatus? = null

    // import 없이 쓴 @Transient 는 kotlin.jvm.Transient(JVM transient 수식어) — JPA 도 저장하지 않는다
    @kotlin.jvm.Transient
    var jvmCached: FooStatus? = null

    // 원소가 enum 인 컬렉션 — 원소 저장 꼴도 이름으로
    @ElementCollection
    @Enumerated(EnumType.STRING)
    var history: MutableSet<FooStatus> = mutableSetOf()

    // 원소가 enum 이 아닌 컬렉션은 대상 밖
    @ElementCollection
    var tags: MutableSet<String> = mutableSetOf()

    // enum 이 맵의 키면 키 저장 꼴은 @MapKeyEnumerated 가 정한다
    @ElementCollection
    @MapKeyEnumerated(EnumType.STRING)
    var labels: MutableMap<FooStatus, String> = mutableMapOf()

    // JSON 컬럼은 Jackson 이 이름으로 쓴다 — Hibernate 는 Map 에 @Enumerated 를 달면 부팅 중에 던진다
    @JdbcTypeCode(SqlTypes.JSON)
    var levels: MutableMap<String, FooStatus> = mutableMapOf()

    // 문자 계열 타입 코드는 이름을 저장한다
    @JdbcTypeCode(SqlTypes.VARCHAR)
    var code: FooStatus = FooStatus.ON

    @JdbcTypeCode(SqlTypes.ENUM)
    var mysqlEnum: FooStatus = FooStatus.ON
}
