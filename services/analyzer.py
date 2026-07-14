from models.column import Column

class Analyzer:

    @staticmethod
    def analyze_column(column):
        stats = {
            "name": column.name,
            "type": column.type,
            "total_count": len(column.values),
            "non_empty_count": len(column.non_empty_values),
            "missing_count": column.get_missing_count(),
            "unique_count": column.get_unique_count(),
        }

        if column.type == Column.TYPE_NUMERIC:
            numbers = column.get_numeric_values()
            if numbers:
                stats["min"] = min(numbers)
                stats["max"] = max(numbers)
                stats["sum"] = sum(numbers)
                stats["mean"] = sum(numbers) / len(numbers)
                stats["median"] = Analyzer._calc_median(numbers)
                stats["std_dev"] = Analyzer._calc_std_dev(numbers, stats["mean"])
                stats["range"] = stats["max"] - stats["min"]

        elif column.type == Column.TYPE_TEXT:
            stats["most_common"] = Analyzer._get_top_values(column.non_empty_values, 5)

        return stats

    @staticmethod
    def analyze_dataset(dataset):
        report = {
            "filename": dataset.get_filename(),
            "total_rows": dataset.get_row_count(),
            "total_columns": dataset.get_column_count(),
            "numeric_columns": len(dataset.get_numeric_columns()),
            "text_columns": len(dataset.get_text_columns()),
            "columns": []
        }

        for column in dataset.columns:
            report["columns"].append(Analyzer.analyze_column(column))

        return report

    @staticmethod
    def _calc_median(numbers):
        sorted_nums = sorted(numbers)
        n = len(sorted_nums)
        mid = n // 2

        if n % 2 == 0:
            return (sorted_nums[mid - 1] + sorted_nums[mid]) / 2
        return sorted_nums[mid]

    @staticmethod
    def _calc_std_dev(numbers, mean):
        if len(numbers) < 2:
            return 0.0
        variance = sum((x - mean) ** 2 for x in numbers) / len(numbers)
        return variance ** 0.5

    @staticmethod
    def _get_top_values(values, top_n):
        counts = {}
        for v in values:
            key = str(v)
            counts[key] = counts.get(key, 0) + 1

        sorted_items = sorted(counts.items(), key=lambda x: x[1], reverse=True)
        return sorted_items[:top_n]
