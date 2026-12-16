package com.example.ecommerce.analytics.flink;

import java.io.Serializable;
import java.sql.PreparedStatement;
import java.sql.SQLException;

@FunctionalInterface
public interface RowBinder<T> extends Serializable {
    void bind(PreparedStatement statement, T record) throws SQLException;
}
