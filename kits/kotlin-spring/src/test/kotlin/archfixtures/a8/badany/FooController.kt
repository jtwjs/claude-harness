package archfixtures.a8.badany

import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.RestController

@RestController
class FooController {
    @GetMapping("/foo")
    fun get(): Any = "x"
}
