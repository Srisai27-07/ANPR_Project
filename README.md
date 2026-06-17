# PlateGuard Pro — Automatic Number Plate Recognition (ANPR) System

A web-based ANPR system that detects, enhances, and recognizes Indian vehicle license plates using image processing and OCR.

## Features

- **Image Upload** — Upload a vehicle image through the web interface
- **Plate Detection** — Haar Cascade classifier locates the number plate region
- **Image Enhancement** — Crops and upscales the plate for better readability
- **OCR Recognition** — EasyOCR reads the plate characters with auto-correction for common misreads
- **Database Verification** — Matches detected plates against a pre-registered vehicle database
- **Owner Lookup** — Displays vehicle owner name and model on successful match

## Tech Stack

| Component | Technology |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript, Tailwind CSS |
| Image Processing | OpenCV, NumPy |
| OCR Engine | EasyOCR (CNN + LSTM based) |
| Database | SQLite |
| Detection | Haar Cascade Classifier |

## Mathematical Concepts Used

- **Matrix Operations** — Images represented as NumPy matrices; slicing for ROI cropping
- **Linear Algebra** — BGR to Grayscale conversion via weighted dot product
- **Polynomial Interpolation** — Bicubic interpolation for 2x image upscaling
- **Integral Images** — Summed area tables for Haar feature computation
- **Convolution** — CNN feature extraction in EasyOCR's neural network
- **Matrix Multiplication** — LSTM layers in EasyOCR's sequence recognition
- **CTC Decoding** — Connectionist Temporal Classification for text sequence output

## Project Structure

```
ANPR_Project/
├── app.py                  # Flask web server & API routes
├── processor.py            # Image processing & OCR pipeline
├── database.py             # SQLite database operations
├── generator.py            # Test data generator
├── haarcascade_russian_plate_number.xml  # Haar Cascade model
├── database/
│   └── plates.db           # Vehicle registration database
├── static/
│   ├── css/                # Stylesheets
│   ├── js/                 # Client-side JavaScript
│   └── images/             # Uploaded & processed images
└── templates/
    └── index.html          # Main web interface
```

## Setup & Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/ANPR_Project.git
   cd ANPR_Project
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install flask opencv-python-headless numpy easyocr
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open in browser**
   ```
   http://127.0.0.1:5001
   ```

## How It Works

1. User uploads a vehicle image via the web UI
2. **Haar Cascade** detects the plate region in the image
3. The plate ROI is cropped and **upscaled 2x** using bicubic interpolation
4. **EasyOCR** reads the text from the enhanced plate image
5. A **post-correction algorithm** fixes common character misreads (D↔0, I↔1, B↔8, etc.)
6. The cleaned plate number is matched against the **SQLite database**
7. Results (owner name, vehicle model, confidence) are displayed on the UI

## Known Limitations

- Haar Cascade trained on Russian plates — may miss some Indian plate formats
- OCR struggles with low-light, glare, motion blur, and damaged plates
- Single-pass OCR without multi-variant consensus
- Exact database matching — no fuzzy/partial matching support

## License

This project was developed for academic purposes.
