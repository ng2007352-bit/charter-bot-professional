# ChartBot Pro (One-File EXE, English OCR)

PyQt5 desktop app that analyzes **stock chart images** with OCR and suggests:
- ✅ Direction bias (long/short/neutral from on-chart annotations)
- ✅ Entry / 🎯 Take Profit / 🛑 Stop Loss (simple heuristics from detected numbers)

**No Tesseract install required** — the EXE bundles **Tesseract (English)**.

> Educational tool only. Not financial advice.

## Run from source (optional)
```bash
pip install -r requirements.txt
python chartbot.py
```

## Build one-file EXE locally (Windows)
Double-click `auto_build.bat`. It will:
- Ensure Python & tools
- Download Tesseract (English) into `./tess`
- Build **one-file** `dist/ChartBot.exe` that contains Tesseract inside

## GitHub Actions (auto-build)
- This repo includes `.github/workflows/build.yml`
- On every push to **main**, CI will:
  1) Download Tesseract (English) into workspace
  2) Build one-file `ChartBot.exe` with PyInstaller (bundled Tesseract)
  3) Upload artifact + publish to **Releases**

## Usage
1. Launch the app
2. Click **Open Chart Image**
3. Press **Analyze**
4. See bias and suggested levels based on OCR text

## Notes
- OCR quality depends on chart clarity (labels, numbers). Clean, high-contrast charts work best.
- Only **English** tessdata is bundled to keep EXE size manageable.
