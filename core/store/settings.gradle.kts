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

rootProject.name = "store"
include(":core:contract", ":core:skill", ":core:turn")
project(":core:contract").projectDir = file("../contract")
project(":core:skill").projectDir = file("../skill")
project(":core:turn").projectDir = file("../turn")
