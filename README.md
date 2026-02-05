## Installation
```bash
git clone https://github.com/ahsanurrahman-sayem/ars-table

python3 -m build && python3 -m pip install .
```

## Usage

```python
from arstable import ARSTable

table = ARSTable(table: str, model: dataclass, db_path, unique_fields:list)

#table: str → takes table name inside the database.
#model: dataclass → is the Class with column names defined inside the class.

#db_path → takes database file path.

#unique_fields:list → by default it's ‘unique_fields=None’ 
# usage - ‘unique_fields=["id","phone"]’
```

## License

[MIT](https://choosealicense.com/licenses/mit/)
