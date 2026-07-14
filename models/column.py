class Column:
    
    TYPE_NUMERIC = "numeric"
    TYPE_TEXT = "text"
    TYPE_DATE = "date"

    def __init__(self, name, values):
        self.name = name
        self.values = values
        self.type = self._detect_type()
        self.non_empty_values = [v for v in values if v is not None and str(v).strip() != ""]

    def _detect_type(self):
        non_empty = [v for v in self.values if v is not None and str(v).strip() != ""]

        if not non_empty:
            return Column.TYPE_TEXT

        numeric_count = 0
        for v in non_empty:
            try:
                float(str(v).replace(",", ""))
                numeric_count += 1
            except ValueError:
                pass

        if numeric_count / len(non_empty) >= 0.8:
            return Column.TYPE_NUMERIC

        date_indicators = ["-", "/", ":"]
        date_count = 0
        for v in non_empty:
            str_v = str(v)
            if any(sep in str_v for sep in date_indicators) and len(str_v) >= 8:
                date_count += 1

        if date_count / len(non_empty) >= 0.8:
            return Column.TYPE_DATE

        return Column.TYPE_TEXT

    def get_numeric_values(self):
        if self.type != Column.TYPE_NUMERIC:
            return []

        result = []
        for v in self.non_empty_values:
            try:
                result.append(float(str(v).replace(",", "")))
            except ValueError:
                pass
        return result

    def get_missing_count(self):
        return len(self.values) - len(self.non_empty_values)

    def get_unique_count(self):
        return len(set(str(v) for v in self.non_empty_values))
