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

rootProject.name = "skill"
include(":contract")
project(":contract").projectDir = file("../contract")
