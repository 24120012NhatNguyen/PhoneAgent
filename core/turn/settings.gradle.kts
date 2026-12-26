pluginManagement {
    repositories {
        mavenCentral()
        gradlePluginPortal()
    }
    plugins {
        kotlin("jvm") version "2.0.21"
    }
}
dependencyResolutionManagement {
    repositories { mavenCentral() }
}
rootProject.name = "turn"
include(":core:contract", ":core:skill", ":core:store")
project(":core:contract").projectDir = file("../contract")
project(":core:skill").projectDir = file("../skill")
project(":core:store").projectDir = file("../store")
