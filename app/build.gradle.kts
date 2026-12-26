plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
}

android {
    namespace = "vn.rongmay.app"
    compileSdk = providers.gradleProperty("compileSdkVersion").get().toInt()
    buildToolsVersion = providers.gradleProperty("buildToolsVersion").get()

    defaultConfig {
        applicationId = "vn.rongmay.app"
        minSdk = providers.gradleProperty("minSdkVersion").get().toInt()
        targetSdk = providers.gradleProperty("targetSdkVersion").get().toInt()
        versionCode = 1
        versionName = "0.1.0"
    }

    buildTypes {
        getByName("release") {
            // Chỉ dùng debug key tạm thời cho bản thử nghiệm mốc A, không phát hành.
            signingConfig = signingConfigs.getByName("debug")
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
        }
    }

    buildFeatures {
        compose = true
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
}

dependencies {
    testImplementation(kotlin("test-junit5"))
    testRuntimeOnly("org.junit.platform:junit-platform-launcher")
    implementation(project(":core:contract"))
    implementation(platform("androidx.compose:compose-bom:${providers.gradleProperty("composeBomVersion").get()}"))
    implementation("androidx.activity:activity-compose:${providers.gradleProperty("activityComposeVersion").get()}")
    implementation("androidx.compose.foundation:foundation")
    implementation("androidx.compose.ui:ui")
}

tasks.withType<Test>().configureEach { useJUnitPlatform() }
