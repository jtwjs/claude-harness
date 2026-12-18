package archfixtures.a8.badmap

import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.RestController

@RestController
class FooController {
    @GetMapping("/foo")
    fun get(): Map<String, Any> = emptyMap()
}
