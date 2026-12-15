package com.example.buildlogic

import org.gradle.api.Project
import org.gradle.api.artifacts.VersionCatalog
import org.gradle.api.artifacts.VersionCatalogsExtension
import org.gradle.api.artifacts.MinimalExternalModuleDependency
import org.gradle.api.provider.Provider

final class VersionCatalogSupport {
    private VersionCatalogSupport() {
    }

    static VersionCatalog catalog(Project project) {
        return project.extensions.getByType(VersionCatalogsExtension).named('libs')
    }

    static String version(Project project, String alias) {
        return catalog(project).findVersion(alias)
                .orElseThrow { new IllegalStateException("Missing version alias '${alias}' in libs.versions.toml") }
                .requiredVersion
    }

    static MinimalExternalModuleDependency library(Project project, String alias) {
        Provider<MinimalExternalModuleDependency> provider = catalog(project).findLibrary(alias)
                .orElseThrow { new IllegalStateException("Missing library alias '${alias}' in libs.versions.toml") }
        return provider.get()
    }

    static File repositoryRoot(Project project) {
        File current = project.projectDir
        while (current != null) {
            if (new File(current, 'build-logic').isDirectory()) {
                return current
            }
            current = current.parentFile
        }
        throw new IllegalStateException("Could not locate repository root containing build-logic from ${project.projectDir}")
    }
}
