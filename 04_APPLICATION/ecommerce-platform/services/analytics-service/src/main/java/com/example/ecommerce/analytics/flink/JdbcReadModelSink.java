package com.example.ecommerce.analytics.flink;

import org.apache.flink.api.connector.sink2.Sink;
import org.apache.flink.api.connector.sink2.SinkWriter;
import org.apache.flink.api.connector.sink2.WriterInitContext;

import java.io.IOException;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.SQLException;
import java.sql.Timestamp;
import java.time.Instant;
import java.time.LocalDate;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;

/**
 * Small JDBC sink using idempotent UPSERT statements. Window results may be
 * re-emitted after recovery; deterministic overwrite keeps read models
 * consistent without requiring Flink's JDBC connector or XA transactions.
 */
public final class JdbcReadModelSink<T> implements Sink<T> {
    private static final long serialVersionUID = 1L;

    private final String jdbcUrl;
    private final String username;
    private final String password;
    private final String sql;
    private final RowBinder<T> binder;

    private JdbcReadModelSink(
            String jdbcUrl, String username, String password, String sql, RowBinder<T> binder) {
        this.jdbcUrl = jdbcUrl;
        this.username = username;
        this.password = password;
        this.sql = sql;
        this.binder = binder;
    }

    public static JdbcReadModelSink<SalesProjectionRecord> salesDaily(
            String jdbcUrl, String username, String password) {
        String sql = """
                INSERT INTO sales_daily (day, currency, order_count, gross_minor, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT (day, currency) DO UPDATE SET
                    order_count = EXCLUDED.order_count,
                    gross_minor = EXCLUDED.gross_minor,
                    updated_at = EXCLUDED.updated_at
                """;
        return new JdbcReadModelSink<>(jdbcUrl, username, password, sql, (statement, record) -> {
            statement.setObject(1, LocalDate.parse(record.day));
            statement.setString(2, record.currency);
            statement.setLong(3, record.orderCount);
            statement.setLong(4, record.grossMinor);
            statement.setTimestamp(5, Timestamp.from(Instant.now()));
        });
    }

    public static JdbcReadModelSink<OrderRateRecord> orderRate(
            String jdbcUrl, String username, String password) {
        String sql = """
                INSERT INTO order_rate (minute, order_count, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT (minute) DO UPDATE SET
                    order_count = EXCLUDED.order_count,
                    updated_at = EXCLUDED.updated_at
                """;
        return new JdbcReadModelSink<>(jdbcUrl, username, password, sql, (statement, record) -> {
            statement.setObject(1, OffsetDateTime.ofInstant(
                    Instant.parse(record.minute), ZoneOffset.UTC));
            statement.setLong(2, record.orderCount);
            statement.setTimestamp(3, Timestamp.from(Instant.now()));
        });
    }

    public static JdbcReadModelSink<FailureSignalRecord> failureSignals(
            String jdbcUrl, String username, String password) {
        String sql = """
                INSERT INTO failure_signals (day, source, reason_code, failure_count, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT (day, source, reason_code) DO UPDATE SET
                    failure_count = EXCLUDED.failure_count,
                    updated_at = EXCLUDED.updated_at
                """;
        return new JdbcReadModelSink<>(jdbcUrl, username, password, sql, (statement, record) -> {
            statement.setObject(1, LocalDate.parse(record.day));
            statement.setString(2, record.source);
            statement.setString(3, record.reasonCode);
            statement.setLong(4, record.failureCount);
            statement.setTimestamp(5, Timestamp.from(Instant.now()));
        });
    }

    @Override
    public SinkWriter<T> createWriter(WriterInitContext context) throws IOException {
        return new JdbcSinkWriter<>(jdbcUrl, username, password, sql, binder);
    }

    private static final class JdbcSinkWriter<T> implements SinkWriter<T> {
        private final String sql;
        private final RowBinder<T> binder;
        private final Connection connection;
        private final PreparedStatement statement;

        private JdbcSinkWriter(
                String jdbcUrl, String username, String password, String sql, RowBinder<T> binder)
                throws IOException {
            this.sql = sql;
            this.binder = binder;
            try {
                this.connection = DriverManager.getConnection(jdbcUrl, username, password);
                this.connection.setAutoCommit(false);
                this.statement = connection.prepareStatement(sql);
            } catch (SQLException ex) {
                throw new IOException("Failed to open analytics read-model JDBC sink", ex);
            }
        }

        @Override
        public void write(T element, Context context) throws IOException {
            try {
                binder.bind(statement, element);
                statement.executeUpdate();
            } catch (SQLException ex) {
                throw new IOException("Failed to upsert analytics read-model row with SQL " + sql, ex);
            }
        }

        @Override
        public void flush(boolean endOfInput) throws IOException {
            try {
                connection.commit();
            } catch (SQLException ex) {
                throw new IOException("Failed to commit analytics read-model sink", ex);
            }
        }

        @Override
        public void close() throws IOException {
            try {
                statement.close();
                connection.close();
            } catch (SQLException ex) {
                throw new IOException("Failed to close analytics read-model sink", ex);
            }
        }
    }
}
