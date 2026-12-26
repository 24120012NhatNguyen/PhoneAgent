plugins {
    kotlin("jvm")
}

kotlin {
    explicitApi()
    jvmToolchain(17)
}

dependencies {
    api(project(if (project == rootProject) ":contract" else ":core:contract"))
    testImplementation(kotlin("test-junit5"))
    testRuntimeOnly("org.junit.platform:junit-platform-launcher")
}

tasks.test {
    useJUnitPlatform()
}
