allprojects {
    repositories {
        google()
        mavenCentral()
    }
}

val newBuildDir: Directory =
    rootProject.layout.buildDirectory
        .dir("../../build")
        .get()
rootProject.layout.buildDirectory.value(newBuildDir)

subprojects {
    val newSubprojectBuildDir: Directory = newBuildDir.dir(project.name)
    project.layout.buildDirectory.value(newSubprojectBuildDir)
    
    // Add this to ensure proper configuration
    project.afterEvaluate {
        // Ensure implementation configuration exists for all projects
        try {
            if (project.configurations.findByName("implementation") == null) {
                project.configurations.create("implementation")
            }
        } catch (e: Exception) {
            // Ignore if configuration already exists or other issues
        }
        
        // Also ensure other common configurations exist
        try {
            if (project.configurations.findByName("api") == null) {
                project.configurations.create("api")
            }
            if (project.configurations.findByName("compileOnly") == null) {
                project.configurations.create("compileOnly")
            }
            if (project.configurations.findByName("runtimeOnly") == null) {
                project.configurations.create("runtimeOnly")
            }
        } catch (e: Exception) {
            // Ignore configuration creation issues
        }
    }
    
    // Configure Android projects specifically
    if (project.hasProperty("android")) {
        project.afterEvaluate {
            try {
                val androidExtension = project.extensions.findByName("android")
                if (androidExtension != null) {
                    // Apply common Android configurations
                    androidExtension as com.android.build.gradle.BaseExtension
                    androidExtension.compileSdkVersion(34)
                }
            } catch (e: Exception) {
                // Ignore Android configuration issues
            }
        }
    }
}

subprojects {
    project.evaluationDependsOn(":app")
}

tasks.register<Delete>("clean") {
    delete(rootProject.layout.buildDirectory)
}