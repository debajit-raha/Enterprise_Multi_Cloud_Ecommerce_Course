package com.example.buildlogic

import org.gradle.api.Plugin
import org.gradle.api.Project

class EcomSpringBootConventionsPlugin implements Plugin<Project> {
    @Override
    void apply(Project project) {
        project.pluginManager.withPlugin('org.springframework.boot') {
            def bom = VersionCatalogSupport.library(project, 'spring-boot-dependencies')
            def webmvc = VersionCatalogSupport.library(project, 'spring-boot-starter-webmvc')
            def actuator = VersionCatalogSupport.library(project, 'spring-boot-starter-actuator')
            def testStarter = VersionCatalogSupport.library(project, 'spring-boot-starter-test')

            project.dependencies {
                implementation platform(bom)
                implementation webmvc
                implementation actuator
                testImplementation testStarter
            }

            project.tasks.named('bootJar') {
                archiveFileName = "${project.name}.jar"
            }
            project.tasks.named('jar') {
                enabled = false
            }
            project.dependencyLocking {
                lockAllConfigurations()
            }
        }
    }
}
