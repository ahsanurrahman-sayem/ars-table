import sqlite3
from dataclasses import is_dataclass, fields


class ARSTable:
    def __init__(self, table: str, model:dataclass , db_path: str, unique_fields=None):
		if not is_dataclass(model):
			raise TypeError("model must be a 'dataclass'.")

		self.table = table
		self.model = model
		self.unique_fields = unique_fields or []
		self.fpath = db_path

		self.createTable()

	def _getSysDbPath(self):
		return self.fpath

	def _mapPythonTypeToSQLite(self, py_type):
		return {
			int: "INTEGER",
			float: "REAL",
			str: "TEXT",
			bool: "INTEGER",
		}.get(py_type, "TEXT")

	def createTable(self):
		with sqlite3.connect(self._getSysDbPath()) as conn:
			cursor = conn.cursor()
			columns_sql = []

			for f in fields(self.model):
				col_type = self._mapPythonTypeToSQLite(f.type)
				col_def = f"{f.name} {col_type}"

				if f.name == "id":
					col_def += " PRIMARY KEY"
				elif f.name in self.unique_fields:
					col_def += " UNIQUE"

				columns_sql.append(col_def)

			query = f"""
				CREATE TABLE IF NOT EXISTS {self.table} (
					{", ".join(columns_sql)}
				);
			"""
			cursor.execute(query)
			conn.commit()
			cursor.close()

	def _isDuplicate(self, conn, **datas):
		# Check if a record already exists with the same values for unique fields
		for field in self.unique_fields:
			if field in datas:
				cursor = conn.cursor()
				query = f"SELECT COUNT(*) FROM {self.table} WHERE {field} = ?"
				cursor.execute(query, (datas[field],))
				exists = cursor.fetchone()[0] > 0
				cursor.close()
				if exists:
					return True
		return False

	def setDatas(self, **datas):
		with sqlite3.connect(_getSysDbPath()) as conn:
			if self._isDuplicate(conn, **datas):
				print(f"[WARN] Duplicate value detected in unique field(s): {self.unique_fields}. Skipping insert.")
				return None

			cursor = conn.cursor()
			cols = ', '.join(datas.keys())
			placeholders = ', '.join(['?'] * len(datas))
			values = tuple(datas.values())
			query = f"INSERT INTO {self.table} ({cols}) VALUES ({placeholders});"
			cursor.execute(query, values)
			conn.commit()
			rowid = cursor.lastrowid
			cursor.close()
			return rowid

	def getAllDatas(self, *columns):
		with sqlite3.connect(_getSysDbPath()) as conn:
			cursor = conn.cursor()
			if columns:
				cols = ", ".join(columns)
				query = f"SELECT {cols} FROM {self.table} ORDER BY rowid DESC;"
			else:
				query = f"SELECT * FROM {self.table} ORDER BY rowid DESC;"
			cursor.execute(query)
			rows = cursor.fetchall()
			cursor.close()
			return [self.model(*row) for row in rows]
	
	def getDatasWithLimit(self, *columns,limit):
		with sqlite3.connect(_getSysDbPath()) as conn:
			cursor = conn.cursor()
			if columns:
				cols = ", ".join(columns)
				query = f"SELECT {cols} FROM {self.table} ORDER BY rowid DESC LIMIT {limit};"
			else:
				query = f"SELECT * FROM {self.table} ORDER BY rowid DESC LIMIT {limit};"
			cursor.execute(query)
			rows = cursor.fetchall()
			cursor.close()
			return [self.model(*row) for row in rows]
	
	def getDatasWithKey(self, column: dict):
		with sqlite3.connect(_getSysDbPath()) as conn:
			cursor = conn.cursor()
	
			col_name, col_value = next(iter(column.items()))
			query = f"""
				SELECT	*
				FROM	{self.table}
				WHERE	{col_name} = ?
				ORDER BY	rowid	DESC;
			"""
			cursor.execute(query, (col_value,))
			rows = cursor.fetchall()
			cursor.close()
			return [self.model(*row) for row in rows]

	def clearTable(self):
		with sqlite3.connect(_getSysDbPath()) as conn:
			cursor = conn.cursor()
			cursor.execute(f"DELETE FROM {self.table}")
			conn.commit()
			cursor.close()

	def delTable(self):
		with sqlite3.connect(_getSysDbPath()) as conn:
			conn.execute(f"DROP TABLE IF EXISTS {self.table}")
			conn.commit()
	
	def updateByKey(self, match: dict, updates: dict):
		if not match or not updates:
			return 0

		match_col, match_val = next(iter(match.items()))

		set_clause = ", ".join(f"{k} = ?" for k in updates.keys())
		values = tuple(updates.values()) + (match_val,)

		query = f"""
			UPDATE	{self.table}
			SET	{set_clause}
			WHERE	{match_col} = ?;
		"""
		with sqlite3.connect(self._getSysDbPath()) as conn:
			cursor = conn.cursor()
			cursor.execute(query, values)
			conn.commit()
			count = cursor.rowcount
			cursor.close()
			return count
		
	def deleteByKey(self, match: dict):
		if not match:
			return 0

		col, val = next(iter(match.items()))

		query = f"""
			DELETE FROM	{self.table}
			WHERE {col} = ?;
		"""

		with sqlite3.connect(self._getSysDbPath()) as conn:
			cursor = conn.cursor()
			cursor.execute(query, (val,))
			conn.commit()
			count = cursor.rowcount
			cursor.close()
			return count
