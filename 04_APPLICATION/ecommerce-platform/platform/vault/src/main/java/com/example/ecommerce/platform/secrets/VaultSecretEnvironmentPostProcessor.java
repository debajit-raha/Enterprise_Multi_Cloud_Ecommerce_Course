package com.example.ecommerce.platform.secrets;

import org.springframework.boot.EnvironmentPostProcessor;
import org.springframework.boot.SpringApplication;
import org.springframework.core.env.ConfigurableEnvironment;
import org.springframework.core.env.MapPropertySource;

import java.util.LinkedHashMap;
import java.util.Map;

/**
 * Injects Spring datasource URL from Vault KV v2 and short-lived dynamic
 * database credentials from Vault's database secrets engine before the
 * DataSource/Flyway beans are created. Disabled unless
 * ecommerce.secrets.vault.enabled=true. Token is read from VAULT_TOKEN (or
 * ecommerce.secrets.vault.token) and is never logged.
 */
public class VaultSecretEnvironmentPostProcessor implements EnvironmentPostProcessor {
    public static final String ENABLED_PROPERTY = "ecommerce.secrets.vault.enabled";
    public static final String ADDR_PROPERTY = "ecommerce.secrets.vault.addr";
    public static final String TOKEN_PROPERTY = "ecommerce.secrets.vault.token";
    public static final String KV_PATH_PROPERTY = "ecommerce.secrets.vault.kv-path";
    public static final String KV_DB_URL_KEY_PROPERTY = "ecommerce.secrets.vault.kv-db-url-key";
    public static final String DB_ROLE_PROPERTY = "ecommerce.secrets.vault.db-role";

    @Override
    public void postProcessEnvironment(ConfigurableEnvironment environment, SpringApplication application) {
        if (application == null) {
            throw new IllegalArgumentException("SpringApplication must not be null");
        }
        if (!environment.getProperty(ENABLED_PROPERTY, Boolean.class, false)) {
            return;
        }
        String addr = firstNonBlank(
                environment.getProperty(ADDR_PROPERTY),
                environment.getProperty("VAULT_ADDR"),
                "http://127.0.0.1:8200");
        String token = firstNonBlank(
                environment.getProperty(TOKEN_PROPERTY),
                environment.getProperty("VAULT_TOKEN"),
                "");
        if (token.isBlank()) {
            throw new IllegalStateException(
                    "Vault secret injection is enabled but no VAULT_TOKEN/secret token was supplied");
        }
        String kvPath = environment.getProperty(KV_PATH_PROPERTY, "secret/data/order-service/config");
        String dbUrlKey = environment.getProperty(KV_DB_URL_KEY_PROPERTY, "db-url");
        String dbRole = environment.getProperty(DB_ROLE_PROPERTY, "order-service-app");

        VaultClient client = new VaultClient(addr, token);
        String jdbcUrl = client.readKvValue(kvPath, dbUrlKey);
        VaultClient.DatabaseCredentials credentials = client.readDatabaseCredentials(dbRole);

        Map<String, Object> injected = new LinkedHashMap<>();
        injected.put("spring.datasource.url", jdbcUrl);
        injected.put("spring.datasource.username", credentials.username());
        injected.put("spring.datasource.password", credentials.password());
        injected.put("vault.database.lease-id", credentials.leaseId());
        injected.put("vault.database.lease-duration-seconds", credentials.leaseDurationSeconds());
        environment.getPropertySources().addFirst(new MapPropertySource("vaultSecrets", injected));
        Runtime.getRuntime().addShutdownHook(new Thread(() -> {
            try {
                client.revokeLease(credentials.leaseId());
            } catch (RuntimeException ex) {
                // Lease expires by TTL if revocation at shutdown is unavailable.
                if (ex.getMessage() != null && ex.getMessage().isBlank()) {
                    return;
                }
            }
        }, "vault-lease-revoke"));
    }

    private static String firstNonBlank(String... values) {
        for (String value : values) {
            if (value != null && !value.isBlank()) {
                return value;
            }
        }
        return "";
    }
}
