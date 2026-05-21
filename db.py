"""Database connectivity and resilient query execution layer."""

from __future__ import annotations

from typing import Any, Iterable, Optional

import mysql.connector
from mysql.connector import Error


class DatabaseManager:
    """Centralized MySQL connection manager with auto-reconnect support."""

    def __init__(self, config: dict[str, Any]):
        self.config = config
        self.connection = None
        self.connect()

    def connect(self) -> None:
        """Create a MySQL connection."""
        self.close()
        self.connection = mysql.connector.connect(**self.config)

    def close(self) -> None:
        """Close active connection safely."""
        try:
            if self.connection and self.connection.is_connected():
                self.connection.close()
        except Error:
            pass

    def ensure_connection(self) -> None:
        """Ensure active connection and ping for liveness."""
        try:
            if self.connection is None or not self.connection.is_connected():
                self.connect()
            else:
                self.connection.ping(reconnect=True, attempts=3, delay=1)
        except Error:
            self.connect()

    def execute(
        self,
        query: str,
        params: Optional[Iterable[Any]] = None,
        *,
        fetchone: bool = False,
        fetchall: bool = False,
        commit: bool = False,
    ) -> Any:
        """Execute parameterized query with retry on transient errors."""
        last_error = None
        for _ in range(2):
            cursor = None
            try:
                self.ensure_connection()
                cursor = self.connection.cursor(dictionary=True)
                cursor.execute(query, tuple(params or ()))
                if commit:
                    self.connection.commit()
                if fetchone:
                    return cursor.fetchone()
                if fetchall:
                    return cursor.fetchall()
                return cursor.lastrowid
            except Error as err:
                last_error = err
                try:
                    if self.connection:
                        self.connection.rollback()
                except Error:
                    pass
                self.connect()
            finally:
                if cursor:
                    cursor.close()

        if last_error:
            raise last_error
        return None
