plugins {
    base
}

tasks.register("test") {
    group = "verification"
    description = "Chạy test của mọi module lõi được tự nhận."
    dependsOn(subprojects.map { it.tasks.named("test") })
}
