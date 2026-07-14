from models.column import Column


class Dataset:
    
    def __init__(self, filepath, headers, rows):
        self.filepath = filepath
        self.headers = headers
        self.rows = rows
        self.columns = self._build_columns()

    def _build_columns(self):
        
        columns = []
        for i, header in enumerate(self.headers):
            values = [row[i] if i < len(row) else None for row in self.rows]
            columns.append(Column(header, values))
        return columns

    def get_row_count(self):
        return len(self.rows)

    def get_column_count(self):
        return len(self.headers)

    def get_column(self, name):
        for col in self.columns:
            if col.name == name:
                return col
        return None

    def get_numeric_columns(self):
        return [c for c in self.columns if c.type == Column.TYPE_NUMERIC]

    def get_text_columns(self):
        return [c for c in self.columns if c.type == Column.TYPE_TEXT]

    def get_filename(self):
        import os
        return os.path.basename(self.filepath)
