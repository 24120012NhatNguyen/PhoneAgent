plugins {
    id("com.android.application") apply false
    id("org.jetbrains.kotlin.android") apply false
    id("org.jetbrains.kotlin.plugin.compose") apply false
    kotlin("jvm") apply false
}

subprojects {
    group = "vn.rongmay"
    version = "0.1.0"
}
