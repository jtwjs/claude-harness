package archfixtures.a9.bad

import io.swagger.v3.oas.annotations.Operation
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.PostMapping
import org.springframework.web.bind.annotation.RestController

@RestController
class FooController {
    @Operation(summary = "조회")
    @GetMapping("/foo")
    fun get(): String = "x"

    @PostMapping("/foo")
    fun create(): String = "x"
}
