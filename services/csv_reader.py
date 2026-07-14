import csv
from models.dataset import Dataset


class CSVReader:

    @staticmethod
    def read(filepath):
        try:
            with open(filepath, "r", encoding="utf-8-sig", newline="") as file:
                reader = csv.reader(file)
                all_rows = list(reader)

            if not all_rows:
                return False, "The CSV file is empty."

            headers = [h.strip() for h in all_rows[0]]
            rows = all_rows[1:]

            if not headers:
                return False, "No headers found in the CSV file."

            cleaned_rows = []
            for row in rows:
                cleaned = [cell.strip() if cell else "" for cell in row]
                cleaned_rows.append(cleaned)

            dataset = Dataset(filepath, headers, cleaned_rows)
            return True, dataset

        except FileNotFoundError:
            return False, f"File not found: {filepath}"
        except UnicodeDecodeError:
            return False, "Cannot decode file. Please save your CSV as UTF-8."
        except csv.Error as e:
            return False, f"CSV parsing error: {str(e)}"
        except Exception as e:
            return False, f"Error reading file: {str(e)}"
