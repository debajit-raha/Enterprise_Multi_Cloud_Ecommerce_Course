package com.example.ecommerce.audit.service;

import com.example.ecommerce.audit.config.AuditArchiveProperties;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

@Component
public class AuditMaintenanceWorker {
    private static final Logger log = LoggerFactory.getLogger(AuditMaintenanceWorker.class);

    private final AuditArchiveService archiveService;
    private final AuditArchiveProperties properties;

    public AuditMaintenanceWorker(AuditArchiveService archiveService, AuditArchiveProperties properties) {
        this.archiveService = archiveService;
        this.properties = properties;
    }

    @Scheduled(
            fixedDelayString = "${ecommerce.audit.archive.poll-interval-ms:3600000}",
            initialDelayString = "${ecommerce.audit.archive.initial-delay-ms:60000}")
    public void scheduledMaintenance() {
        if (!properties.isSchedulingEnabled() || !properties.isEnabled()) {
            return;
        }
        try {
            AuditArchiveService.ArchiveResult result = archiveService.runScheduledArchive();
            if (result.archived() > 0 || result.failed() > 0) {
                log.info("Audit maintenance archived={} dropped={} failed={}",
                        result.archived(), result.dropped(), result.failed());
            }
        } catch (RuntimeException ex) {
            log.error("Audit maintenance cycle failed", ex);
        }
    }
}
