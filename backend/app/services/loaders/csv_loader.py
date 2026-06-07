import pandas as pd
from typing import List, Dict
import logging
import os

logger = logging.getLogger(__name__)

class CSVLoader:
    def load(self, file_path: str) -> List[Dict[str, any]]:
        """
        Load CSV file and convert to text representation.

        Returns:
            List with single dict containing 'text' and 'page' (set to 1 for CSV)

        Raises:
            ValueError: If CSV is corrupted, empty, or cannot be read
            OSError: If file cannot be accessed
            ImportError: If pandas is not installed
        """
        try:
            # Check if file is accessible
            if not os.path.exists(file_path):
                raise OSError(f"File not found: {file_path}")

            # Check file size to avoid memory issues
            file_size = os.path.getsize(file_path)
            if file_size > 100 * 1024 * 1024:  # 100MB limit for CSV
                raise ValueError(f"CSV file too large: {file_size / (1024*1024):.2f}MB (max 100MB)")

            # Try to read CSV with different encodings if needed
            try:
                df = pd.read_csv(file_path)
            except UnicodeDecodeError:
                # Try with latin-1 encoding
                df = pd.read_csv(file_path, encoding='latin-1')
                logger.info(f"Loaded CSV with latin-1 encoding from {file_path}")

            if df.empty:
                raise ValueError("CSV file is empty")

            # Limit number of rows for large files
            max_rows = 1000
            if len(df) > max_rows:
                logger.warning(f"CSV has {len(df)} rows, limiting to first {max_rows} for processing")
                df = df.head(max_rows)

            text_parts = []
            text_parts.append(f"CSV with {len(df)} rows and {len(df.columns)} columns")
            text_parts.append(f"Columns: {', '.join(df.columns)}")
            text_parts.append("\nData:")

            for idx, row in df.iterrows():
                if idx >= 50:  # Limit preview rows
                    text_parts.append(f"... and {len(df) - 50} more rows")
                    break
                row_text = " | ".join([f"{col}: {val}" for col, val in row.items()])
                text_parts.append(row_text)

            text = '\n'.join(text_parts)

            logger.info(f"Loaded CSV with {len(df)} rows from {file_path}")

            return [{
                'text': text,
                'page': 1
            }]

        except FileNotFoundError as e:
            logger.error(f"File not found: {file_path}")
            raise OSError(f"File not found: {file_path}") from e
        except PermissionError as e:
            logger.error(f"Permission denied: {file_path}")
            raise OSError(f"Permission denied: {file_path}") from e
        except pd.errors.EmptyDataError as e:
            logger.error(f"CSV file is empty: {file_path}")
            raise ValueError("CSV file is empty") from e
        except pd.errors.ParserError as e:
            logger.error(f"CSV parsing error: {file_path} - {e}")
            raise ValueError(f"Invalid CSV format: {str(e)}") from e
        except ValueError as e:
            # Re-raise validation errors
            logger.error(f"CSV validation error: {file_path} - {e}")
            raise
        except ImportError as e:
            logger.error(f"Missing pandas dependency: {e}")
            raise ImportError("pandas is required for CSV processing") from e
        except Exception as e:
            logger.error(f"Unexpected error loading CSV {file_path}: {e}")
            raise ValueError(f"Failed to load CSV: {str(e)}") from e
