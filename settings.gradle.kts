import java.util.Properties

pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
    val kotlinVersion = providers.gradleProperty("kotlinVersion").get()
    val androidGradlePluginVersion = providers.gradleProperty("androidGradlePluginVersion").get()
    plugins {
        id("com.android.application") version androidGradlePluginVersion
        id("org.jetbrains.kotlin.android") version kotlinVersion
        id("org.jetbrains.kotlin.plugin.compose") version kotlinVersion
        kotlin("jvm") version kotlinVersion
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "rong-may"

include(":core")
val coreDirectory = file("core")
coreDirectory.listFiles()
    ?.filter { it.isDirectory && File(it, "build.gradle.kts").isFile }
    ?.sortedBy { it.name }
    ?.forEach { module ->
        include(":core:${module.name}")
        project(":core:${module.name}").projectDir = module
    }

fun hasAndroidSdk(): Boolean {
    val candidates = sequenceOf(
        System.getenv("ANDROID_HOME"),
        System.getenv("ANDROID_SDK_ROOT"),
        runCatching {
            val properties = Properties()
            file("local.properties").takeIf(File::isFile)?.inputStream()?.use(properties::load)
            properties.getProperty("sdk.dir")
        }.getOrNull()
    )
    return candidates.filterNotNull().map(::File).any { it.isDirectory }
}

if (hasAndroidSdk()) {
    include(":app")
}
