plugins {
    kotlin("jvm")
}

kotlin {
    explicitApi()
    jvmToolchain(17)
}

dependencies {
    api(project(":core:skill"))
    testImplementation(project(if (rootProject.name == "store") ":" else ":core:store"))
    testImplementation(kotlin("test-junit5"))
    testRuntimeOnly("org.junit.platform:junit-platform-launcher")
}

tasks.test {
    useJUnitPlatform()
    systemProperty("java.io.tmpdir", layout.buildDirectory.dir("tmp/test").get().asFile.absolutePath)
    systemProperty("dayDu", providers.gradleProperty("dayDu").getOrElse("false"))
}
