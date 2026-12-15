package com.example.ecommerce.analytics.repository;

import com.example.ecommerce.analytics.domain.FailureSignal;
import com.example.ecommerce.analytics.domain.OrderRateBucket;
import com.example.ecommerce.analytics.domain.SalesDaily;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.time.LocalDate;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;

@Repository
public class JdbcAnalyticsRepository implements AnalyticsRepository {
    private final JdbcTemplate jdbcTemplate;

    public JdbcAnalyticsRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public List<SalesDaily> findSales(LocalDate from, LocalDate to, String currency) {
        return jdbcTemplate.query("""
                        SELECT day, currency, order_count, gross_minor, updated_at
                        FROM sales_daily
                        WHERE day >= ? AND day <= ? AND currency = ?
                        ORDER BY day ASC
                        """,
                (rs, rowNum) -> mapSales(rs),
                from, to, currency);
    }

    @Override
    public List<OrderRateBucket> findOrderRate(Instant from, Instant to) {
        return jdbcTemplate.query("""
                        SELECT minute, order_count, updated_at
                        FROM order_rate
                        WHERE minute >= ? AND minute <= ?
                        ORDER BY minute ASC
                        """,
                (rs, rowNum) -> new OrderRateBucket(
                        toInstant(rs.getObject("minute", OffsetDateTime.class)),
                        rs.getLong("order_count"),
                        toInstant(rs.getObject("updated_at", OffsetDateTime.class))),
                toOffsetDateTime(from), toOffsetDateTime(to));
    }

    @Override
    public List<FailureSignal> findFailures(LocalDate from, LocalDate to, String source) {
        StringBuilder sql = new StringBuilder("""
                SELECT day, source, reason_code, failure_count, updated_at
                FROM failure_signals
                WHERE day >= ? AND day <= ?
                """);
        List<Object> args = new ArrayList<>();
        args.add(from);
        args.add(to);
        if (source != null) {
            sql.append(" AND source = ?");
            args.add(source);
        }
        sql.append(" ORDER BY day ASC, source ASC, reason_code ASC");
        return jdbcTemplate.query(sql.toString(), (rs, rowNum) -> mapFailure(rs), args.toArray());
    }

    private static SalesDaily mapSales(ResultSet rs) throws SQLException {
        return new SalesDaily(
                rs.getObject("day", LocalDate.class),
                rs.getString("currency"),
                rs.getLong("order_count"),
                rs.getLong("gross_minor"),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)));
    }

    private static FailureSignal mapFailure(ResultSet rs) throws SQLException {
        return new FailureSignal(
                rs.getObject("day", LocalDate.class),
                rs.getString("source"),
                rs.getString("reason_code"),
                rs.getLong("failure_count"),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)));
    }

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }
}
