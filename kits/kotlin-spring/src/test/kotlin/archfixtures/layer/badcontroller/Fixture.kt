package archfixtures.layer.badcontroller

interface FooRepository

class FooController(
    private val repository: FooRepository,
)
