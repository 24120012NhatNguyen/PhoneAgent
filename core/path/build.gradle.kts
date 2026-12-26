plugins {
    kotlin("jvm")
}

group = "vn.rongmay.core"
version = "0.1.0"

kotlin {
    explicitApi()
    jvmToolchain(17)
    compilerOptions {
        jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17)
    }
}

dependencies {
    testImplementation(kotlin("test-junit5"))
    testRuntimeOnly("org.junit.platform:junit-platform-launcher")
}

tasks.test {
    useJUnitPlatform()
    inputs.property("routeSeed", providers.environmentVariable("ROUTE_SEED").orElse("230045"))
    inputs.property("routeDeep", providers.environmentVariable("ROUTE_DEEP").orElse("0"))
}

tasks.jar {
    manifest {
        attributes["Automatic-Module-Name"] = "vn.rongmay.core.path"
        attributes["Implementation-Title"] = "Rong May Path"
        attributes["Implementation-Version"] = project.version.toString()
    }
}
