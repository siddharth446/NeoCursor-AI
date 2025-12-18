plugins {
    id("com.android.application")
    id("kotlin-android")
    // The Flutter Gradle Plugin must be applied after the Android and Kotlin Gradle plugins.
    id("dev.flutter.flutter-gradle-plugin")
}

android {
    namespace = "com.example.myai"
    compileSdk = 34
    ndkVersion = "25.1.8937393"

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = JavaVersion.VERSION_17.toString()
    }

    defaultConfig {
        // TODO: Specify your own unique Application ID (https://developer.android.com/studio/build/application-id.html).
        applicationId = "com.example.myai"
        // You can update the following values to match your application needs.
        // For more information, see: https://flutter.dev/to/review-gradle-config.
        minSdk = flutter.minSdkVersion
        targetSdk = 34
        versionCode = 1
        versionName = "1.0"
    }

    buildTypes {
        release {
            // TODO: Add your own signing config for the release build.
            // Signing with the debug keys for now, so `flutter run --release` works.
            signingConfig = signingConfigs.getByName("debug")
        }
    }
}

// Ensure common configurations exist
try {
    if (configurations.findByName("implementation") == null) {
        configurations.create("implementation")
    }
    if (configurations.findByName("api") == null) {
        configurations.create("api")
    }
    if (configurations.findByName("compileOnly") == null) {
        configurations.create("compileOnly")
    }
    if (configurations.findByName("runtimeOnly") == null) {
        configurations.create("runtimeOnly")
    }
} catch (e: Exception) {
    // Ignore configuration creation issues
}

flutter {
    source = "../.."
}
