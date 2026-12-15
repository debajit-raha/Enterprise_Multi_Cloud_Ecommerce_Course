# COMP-01 Local Proof Modules

These are minimal compatibility proof fixtures only — not application service code.

- `java-spring-gradle/`: minimal Spring Boot 4.2.0, Java 21 (Temurin), Gradle 9.9.4 wrapper proof with one context test.
- `maven/`: minimal Maven 3.10.3 validate proof under Java 21.

No cloud credentials, no cloud APIs and no application domain code are used.
Observability evidence is written to `03_COMPATIBILITY/evidence/`.
