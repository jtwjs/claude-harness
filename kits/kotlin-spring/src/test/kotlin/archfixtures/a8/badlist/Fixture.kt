package archfixtures.a8.badlist

import jakarta.persistence.Entity
import jakarta.persistence.Id
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.RestController

@Entity
class FooEntity(
    @Id val fooId: Long,
)

@RestController
class FooController {
    @GetMapping("/foos")
    fun list(): List<FooEntity> = emptyList()
}
