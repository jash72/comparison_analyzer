"""
reader.py

Responsible for reading supported log/configuration files.

Supported formats:
- .txt
- .csv
- .xls
- .xlsx

Returns:
    List[str]
"""

from pathlib import Path
from typing import List

import pandas as pd


class FileReader:

    SUPPORTED_FORMATS = {
        ".txt",
        ".csv",
        ".xls",
        ".xlsx"
    }

    def read(self, file_path: str) -> List[str]:
        """
        Detect file type and read its contents.

        Args:
            file_path (str)

        Returns:
            List[str]
        """

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"File not found: {file_path}"
            )

        extension = path.suffix.lower()

        if extension not in self.SUPPORTED_FORMATS:
            raise ValueError(
                f"Unsupported file type: {extension}"
            )

        if extension == ".txt":
            return self._read_txt(path)

        if extension == ".csv":
            return self._read_csv(path)

        return self._read_excel(path)

    # --------------------------------------------------

    def _read_txt(self, path: Path) -> List[str]:

        with open(
            path,
            "r",
            encoding="utf-8",
            errors="ignore"
        ) as file:

            return [line.rstrip("\n") for line in file]

    # --------------------------------------------------

    def _read_csv(self, path: Path) -> List[str]:

        df = pd.read_csv(
            path,
            header=None,
            dtype=str,
            keep_default_na=False
        )

        return (
            df.iloc[:, 0]
            .astype(str)
            .tolist()
        )

    # --------------------------------------------------

    def _read_excel(self, path: Path) -> List[str]:

        df = pd.read_excel(
            path,
            header=None,
            dtype=str
        ).fillna("")

        return (
            df.iloc[:, 0]
            .astype(str)
            .tolist()
        )