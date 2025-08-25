# ChartBot Pro - One-file build (bundles Tesseract ENG)
# Educational tool only. Not financial advice.

import sys, os, ctypes
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFileDialog, QTextEdit, QMessageBox, QAction
)
from PyQt5.QtGui import QPixmap, QIcon
from PyQt5.QtCore import Qt
from PIL import Image
import pytesseract

APP_TITLE = "ChartBot Pro"
VERSION = "2.0.0"

def bundled_base_dir():
    # When packaged by PyInstaller --onefile, files are extracted to sys._MEIPASS
    return getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))

def configure_tesseract():
    base = bundled_base_dir()
    # Expecting layout created by build scripts: tess/tesseract.exe and tess/tessdata/eng.traineddata
    local_tess = os.path.join(base, "tess", "tesseract.exe")
    if os.path.exists(local_tess):
        pytesseract.pytesseract.tesseract_cmd = local_tess
        os.environ["TESSDATA_PREFIX"] = os.path.join(base, "tess")
        return local_tess

    # Fallbacks (if running from source without bundle)
    candidates = [
        os.path.join(os.path.dirname(__file__), "tess", "tesseract.exe"),
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    ]
    for p in candidates:
        if os.path.exists(p):
            pytesseract.pytesseract.tesseract_cmd = p
            os.environ["TESSDATA_PREFIX"] = os.path.dirname(p)
            return p
    return None

def parse_levels_from_text(text: str):
    import re
    nums = re.findall(r"\b\d{1,6}(?:\.\d{1,4})?\b", text.replace(',', ''))
    vals = []
    for n in nums[:12]:
        try:
            f = float(n)
            if f > 0:
                vals.append(f)
        except:
            pass
    vals.sort()
    if not vals:
        return None
    if len(vals) >= 3:
        mid = vals[len(vals)//2]
        entry = mid
        stop = max(vals[0], entry * 0.99)
        take = entry * 1.02
    elif len(vals) == 2:
        entry = sum(vals) / 2
        stop = min(vals) * 0.99
        take = max(vals) * 1.01
    else:
        entry = vals[0]
        stop = entry * 0.99
        take = entry * 1.02
    return entry, take, stop

def bias_from_text(text: str) -> str:
    U = text.upper()
    long_hits = any(w in U for w in ["BUY", "LONG", "BULL", "SUPPORT"])
    short_hits = any(w in U for w in ["SELL", "SHORT", "BEAR", "RESISTANCE"])
    if long_hits and not short_hits:
        return "📈 Long bias (from annotations)"
    if short_hits and not long_hits:
        return "📉 Short bias (from annotations)"
    return "⚖️ Neutral (no clear annotations found)"

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_TITLE)
        self.setMinimumSize(980, 640)
        self.setWindowIcon(QIcon("icon.ico"))
        self.image_path = None

        self._tesseract_path = configure_tesseract()

        menubar = self.menuBar()
        help_menu = menubar.addMenu("&Help")
        about_action = QAction("&About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

        central = QWidget()
        self.setCentralWidget(central)
        v = QVBoxLayout(central)

        top = QHBoxLayout()
        self.btn_open = QPushButton("Open Chart Image")
        self.btn_open.clicked.connect(self.open_image)
        self.btn_analyze = QPushButton("Analyze")
        self.btn_analyze.setEnabled(False)
        self.btn_analyze.clicked.connect(self.analyze_image)
        top.addWidget(self.btn_open)
        top.addWidget(self.btn_analyze)
        top.addStretch(1)
        v.addLayout(top)

        self.preview = QLabel("No image loaded")
        self.preview.setAlignment(Qt.AlignCenter)
        self.preview.setStyleSheet("QLabel{background:#111;color:#bbb;padding:10px;}")
        v.addWidget(self.preview, 3)

        self.out = QTextEdit()
        self.out.setReadOnly(True)
        v.addWidget(self.out, 2)

        self.statusBar().showMessage(f"Tesseract: {self._tesseract_path or 'not found'}  |  v{VERSION}")

    def show_about(self):
        QMessageBox.information(self, "About", f"{APP_TITLE} v{VERSION}\n\n"
                                "Upload a stock chart image, OCR on-chart text and price labels, and get:\n"
                                "• Direction bias\n• Suggested Entry / TP / SL (heuristic)\n\n"
                                "Educational tool only. Not financial advice.")

    def open_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open Chart Image", "", "Images (*.png *.jpg *.jpeg *.bmp)")
        if not path:
            return
        self.image_path = path
        pix = QPixmap(path)
        if pix.isNull():
            self.preview.setText("Failed to load image preview.")
        else:
            self.preview.setPixmap(pix.scaledToWidth(900, Qt.SmoothTransformation))
        self.btn_analyze.setEnabled(True)
        self.out.setPlainText(f"Loaded: {os.path.basename(path)}\nTesseract: {self._tesseract_path or 'not found'}")

    def analyze_image(self):
        if not self.image_path:
            QMessageBox.warning(self, "No image", "Please open a chart image first.")
            return
        try:
            text = ""
            if self._tesseract_path and os.path.exists(self._tesseract_path):
                text = pytesseract.image_to_string(Image.open(self.image_path), lang="eng")
            else:
                text = "(Tesseract not found in bundle)"
            bias = bias_from_text(text)
            levels = parse_levels_from_text(text)
            lines = [
                f"File: {os.path.basename(self.image_path)}",
                f"Tesseract: {self._tesseract_path or 'not found'}",
                "",
                f"Bias: {bias}",
            ]
            if levels:
                entry, take, stop = levels
                lines += ["", f"Suggested Entry: {entry:.4f}", f"Take Profit:     {take:.4f}", f"Stop Loss:       {stop:.4f}"]
            else:
                lines += ["", "Could not infer numeric levels from OCR."]
            lines += ["", "OCR Preview:", text[:1000] if text else "(empty)"]
            self.out.setPlainText("\n".join(lines))
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

def main():
    app = QApplication(sys.argv)
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        pass
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
