from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

class TextLoader:
    def load(self, file_path: str) -> List[Dict[str, any]]:
        """
        Load TXT or MD file and extract text.

        Returns:
            List with single dict containing 'text' and 'page' (set to 1 for text files)
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()

            if not text.strip():
                raise ValueError("File is empty")

            logger.info(f"Loaded text file from {file_path}")

            return [{
                'text': text,
                'page': 1
            }]

        except UnicodeDecodeError:
            try:
                with open(file_path, 'r', encoding='latin-1') as f:
                    text = f.read()
                logger.info(f"Loaded text file with latin-1 encoding from {file_path}")
                return [{
                    'text': text,
                    'page': 1
                }]
            except Exception as e:
                logger.error(f"Error loading text file {file_path}: {e}")
                raise ValueError(f"Failed to load text file: {str(e)}")
        except Exception as e:
            logger.error(f"Error loading text file {file_path}: {e}")
            raise ValueError(f"Failed to load text file: {str(e)}")
