import re
import sqlite3
from collections.abc import Mapping
from typing import Any

from .repository import Repository


class SQLRepository(Repository):
    """Generic repository for a SQLite table."""

    _IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

    def __init__(
        self,
        table_name: str,
        database_path: str = "students.db",
        id_column: str = "id",
        connection: sqlite3.Connection | None = None,
    ) -> None:
        self._validate_identifier(table_name, "table_name")
        self._validate_identifier(id_column, "id_column")

        self.table_name = table_name
        self.id_column = id_column
        self._connection = connection or sqlite3.connect(database_path)

    @classmethod
    def _validate_identifier(cls, value: str, name: str) -> None:
        if not cls._IDENTIFIER_PATTERN.fullmatch(value):
            raise ValueError(f"Invalid SQL {name}: {value!r}")

    def _table(self) -> str:
        return f'"{self.table_name}"'

    def findAll(self) -> list[dict[str, Any]]:
        cursor = self._connection.execute(f"SELECT * FROM {self._table()}")
        columns = [column[0] for column in cursor.description or ()]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def findById(self, entity_id: Any) -> dict[str, Any] | None:
        cursor = self._connection.execute(
            f"SELECT * FROM {self._table()} "
            f'WHERE "{self.id_column}" = ?',
            (entity_id,),
        )
        row = cursor.fetchone()
        if row is None:
            return None

        columns = [column[0] for column in cursor.description or ()]
        return dict(zip(columns, row))

    def save(self, entity: Mapping[str, Any]) -> dict[str, Any]:
        values = dict(entity)
        if not values:
            raise ValueError("entity must contain at least one field")

        columns = list(values)
        for column in columns:
            self._validate_identifier(column, "column")

        quoted_columns = ", ".join(f'"{column}"' for column in columns)
        placeholders = ", ".join("?" for _ in columns)
        update_columns = [column for column in columns if column != self.id_column]
        entity_id = values.get(self.id_column)

        if entity_id is not None and self.findById(entity_id) is not None:
            if update_columns:
                assignments = ", ".join(f'"{column}" = ?' for column in update_columns)
                parameters = [values[column] for column in update_columns]
                parameters.append(entity_id)
                self._connection.execute(
                    f"UPDATE {self._table()} SET {assignments} "
                    f'WHERE "{self.id_column}" = ?',
                    parameters,
                )
        else:
            cursor = self._connection.execute(
                f"INSERT INTO {self._table()} ({quoted_columns}) "
                f"VALUES ({placeholders})",
                [values[column] for column in columns],
            )
            if entity_id is None:
                values[self.id_column] = cursor.lastrowid

        self._connection.commit()
        saved = self.findById(values[self.id_column])
        if saved is None:
            raise RuntimeError("The entity could not be retrieved after saving")
        return saved

    def delete(self, entity_id: Any) -> bool:
        cursor = self._connection.execute(
            f'DELETE FROM {self._table()} WHERE "{self.id_column}" = ?',
            (entity_id,),
        )
        self._connection.commit()
        return cursor.rowcount > 0

    def query(self, query: str) -> list[dict[str, Any]]:
        if not query.strip():
            raise ValueError("SQL query must not be empty")

        cursor = self._connection.execute(query)
        if cursor.description is None:
            self._connection.commit()
            return []

        columns = [column[0] for column in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]
