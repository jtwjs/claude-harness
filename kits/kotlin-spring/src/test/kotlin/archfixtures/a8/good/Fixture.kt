package archfixtures.a8.good

import jakarta.persistence.Entity
import jakarta.persistence.Id
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.RestController

@Entity
class FooEntity(
    @Id val fooId: Long,
)

data class FooResponse(
    val id: Long,
) {
    companion object {
        fun from(entity: FooEntity) = FooResponse(entity.fooId)
    }
}

@RestController
class FooController {
    @GetMapping("/foo")
    fun get(): FooResponse = FooResponse.from(FooEntity(1))

    @GetMapping("/foos")
    fun list(): List<FooResponse> = emptyList()
}
