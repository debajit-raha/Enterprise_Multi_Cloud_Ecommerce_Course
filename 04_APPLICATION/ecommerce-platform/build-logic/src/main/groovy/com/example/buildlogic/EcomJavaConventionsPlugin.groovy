package com.example.buildlogic

import org.gradle.api.Plugin
import org.gradle.api.Project
import org.gradle.api.plugins.JavaPlugin
import org.gradle.api.plugins.quality.Checkstyle
import org.gradle.api.plugins.quality.CheckstyleExtension
import org.gradle.api.plugins.quality.CheckstylePlugin
import org.gradle.api.tasks.compile.JavaCompile
import org.gradle.api.tasks.testing.Test
import org.gradle.jvm.toolchain.JavaLanguageVersion
import org.gradle.testing.jacoco.plugins.JacocoPlugin
import org.gradle.testing.jacoco.plugins.JacocoPluginExtension
import org.gradle.testing.jacoco.tasks.JacocoReport

class EcomJavaConventionsPlugin implements Plugin<Project> {
    @Override
    void apply(Project project) {
        project.pluginManager.apply(JavaPlugin)
        project.pluginManager.apply(JacocoPlugin)
        project.pluginManager.apply(CheckstylePlugin)

        String javaVersion = VersionCatalogSupport.version(project, 'java')
        project.java {
            toolchain {
                languageVersion = JavaLanguageVersion.of(javaVersion.toInteger())
            }
        }

        project.repositories {
            mavenCentral()
        }

        File repoRoot = VersionCatalogSupport.repositoryRoot(project)
        project.sourceSets.main.java.srcDir(new File(repoRoot, 'platform/observability/src/main/java'))
        project.sourceSets.main.resources.srcDir(new File(repoRoot, 'platform/observability/src/main/resources'))
        project.sourceSets.main.java.srcDir(new File(repoRoot, 'platform/vault/src/main/java'))
        project.sourceSets.main.resources.srcDir(new File(repoRoot, 'platform/vault/src/main/resources'))
        project.dependencies {
            implementation VersionCatalogSupport.library(project, 'micrometer-registry-prometheus')
            implementation VersionCatalogSupport.library(project, 'spring-boot-starter-opentelemetry')
        }

        project.tasks.withType(JavaCompile).configureEach {
            options.encoding = 'UTF-8'
            options.compilerArgs.addAll(['-parameters', '-Xlint:all', '-Werror'])
        }

        project.extensions.configure(JacocoPluginExtension) { ext ->
            ext.toolVersion = VersionCatalogSupport.version(project, 'jacoco')
        }
        project.tasks.named('jacocoTestReport', JacocoReport).configure { reportTask ->
            reportTask.dependsOn project.tasks.named('test')
            reportTask.reports { reports ->
                reports.xml.required = true
                reports.html.required = true
            }
        }

        project.extensions.configure(CheckstyleExtension) { ext ->
            ext.toolVersion = VersionCatalogSupport.version(project, 'checkstyle')
            ext.configFile = new File(VersionCatalogSupport.repositoryRoot(project), 'config/checkstyle/checkstyle.xml')
            ext.maxWarnings = 0
            ext.ignoreFailures = false
        }
        project.tasks.withType(Checkstyle).configureEach { checkTask ->
            checkTask.reports { reports ->
                reports.xml.required = true
                reports.html.required = true
            }
        }

        project.tasks.withType(Test).configureEach { testTask ->
            testTask.useJUnitPlatform()
            testTask.finalizedBy project.tasks.named('jacocoTestReport')
            testTask.testLogging { logging ->
                logging.events 'passed', 'skipped', 'failed'
                logging.exceptionFormat = 'full'
            }
        }
    }
}
