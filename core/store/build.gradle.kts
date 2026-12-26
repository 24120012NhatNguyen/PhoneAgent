plugins {
    kotlin("jvm")
}

kotlin {
    explicitApi()
    jvmToolchain(17)
}

dependencies {
    api(project(":core:skill"))
    testImplementation(project(if (rootProject.name == "turn") ":" else ":core:turn"))
    testImplementation(kotlin("test-junit5"))
    testRuntimeOnly("org.junit.platform:junit-platform-launcher")
}

tasks.test {
    useJUnitPlatform()
    systemProperty("killSeed", providers.gradleProperty("killSeed").getOrElse("4401"))
    systemProperty("dayDu", providers.gradleProperty("dayDu").getOrElse("false"))
    systemProperty("java.io.tmpdir", layout.buildDirectory.dir("tmp/test").get().asFile.absolutePath)
}
