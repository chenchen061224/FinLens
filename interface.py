import sys
import pandas as pd
from pathlib import Path
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QVBoxLayout, QTableView, QTextEdit,
    QComboBox, QSplitter
)
from PySide6.QtCore import QAbstractTableModel, Qt, QModelIndex


class PandasModel(QAbstractTableModel):
    """Mapping"""

    def __init__(self, df: pd.DataFrame, parent=None):
        super().__init__(parent)
        self._df = df

    def rowCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else self._df.shape[0]

    def columnCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else self._df.shape[1]

    def data(self, index: QModelIndex, role=Qt.DisplayRole):
        if not index.isValid():
            return None
        if role == Qt.DisplayRole:
            value = self._df.iat[index.row(), index.column()]
            return "" if pd.isna(value) else str(value)
        return None

    def headerData(self, section: int, orientation, role=Qt.DisplayRole):
        if role != Qt.DisplayRole:
            return None
        if orientation == Qt.Horizontal:
            return str(self._df.columns[section])
        else:
            return str(section)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Test interface")
        self.resize(1200, 700)

        # === Widgets ===
        self.table = QTableView()
        self.detail = QTextEdit()
        self.detail.setReadOnly(True)

        # Splitting Titles and Contents
        splitter = QSplitter()
        splitter.addWidget(self.table)
        splitter.addWidget(self.detail)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)

        # ComboBox: Choosing data from files
        self.dataset_selector = QComboBox()

        # Choosing data directory
        self.data_dir = Path(__file__).parent / "data"

        # Find all csv files
        self.csv_files = self.find_csv_files()

        # Put them into the dataset selector
        self.dataset_selector.addItems([f.name for f in self.csv_files])

        self.dataset_selector.currentIndexChanged.connect(self.load_dataset)

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.addWidget(self.dataset_selector)
        layout.addWidget(splitter)
        self.setCentralWidget(central)

        self.current_df: pd.DataFrame | None = None
        self.model: PandasModel | None = None

        # Connecting table.clicked with show_row_detail
        self.table.clicked.connect(self.show_row_detail)

        # Load the first file
        if self.csv_files:
            self.load_dataset(0)
        
        else:
            self.detail.setPlainText("Did not find csv files.")
    
    def find_csv_files(self):

        if not self.data_dir.exists():
            return []
        
        return sorted(self.data_dir.glob("*.csv"))

    def load_dataset(self, index: int):
        """Read the file + refreshing window"""
        if not (0 <= index < len(self.csv_files)):
            return
        
        filepath = self.csv_files[index]
        try:
            df = pd.read_csv(filepath)
        except Exception as e:
            self.detail.setPlainText(f"Falied loading {filename} ：\n{e}")
            return

        self.current_df = df
        self.model = PandasModel(df)
        self.table.setModel(self.model)
        self.table.resizeColumnsToContents()

    def show_row_detail(self, index: QModelIndex):
        """Showing stuff on the right side"""
        if self.current_df is None:
            return

        row = index.row()
        row_series = self.current_df.iloc[row]

        title = str(row_series.get("title", ""))
        link = str(row_series.get("link", ""))

        text = f"Title：{title}\nLink：{link}"
        self.detail.setPlainText(text)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())
