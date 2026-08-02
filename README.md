# PlateGuard Pro — Automatic Number Plate Recognition (ANPR) System

PlateGuard Pro is an advanced, web-based Automatic Number Plate Recognition (ANPR) system designed to detect, process, enhance, and recognize vehicle license plates in real-time. Built specifically as a first-year engineering project, it demonstrates the application of fundamental image processing, computer vision (Haar Cascade classifiers), optical character recognition (OCR), database systems, and math concepts to build an end-to-end intelligent traffic tool.

---

## 📸 Project Overview

Managing vehicle flow and checking compliance in modern cities is a significant operational challenge. PlateGuard Pro addresses this by automating plate detection and verification. The system:
1. Accepts vehicle image uploads via a clean web interface.
2. Identifies the number plate region using a computer vision Haar Cascade model.
3. Crops and enhances the license plate using polynomial upscaling (bicubic interpolation) to maximize OCR readability.
4. Performs Optical Character Recognition (OCR) to extract the text.
5. Applies intelligent post-processing heuristics to auto-correct common OCR ambiguities (like '0' vs 'D' or '1' vs 'I').
6. Queries a local SQLite registration database to retrieve owner and vehicle details, presenting the results back to the user instantly.

---

## 🛠️ Tools & Technologies Used

- **Backend & Logic**: Python, Flask (Web Server & REST APIs)
- **Frontend**: HTML5, CSS3, JavaScript (AJAX & dynamic UI state updates)
- **Computer Vision**: OpenCV (Open Source Computer Vision Library)
- **Image Processing/Math**: NumPy (Matrix-based image slicing & operations)
- **OCR Engine**: EasyOCR (Deep learning-based character recognition utilizing PyTorch, ResNet, and LSTM)
- **Database**: SQLite (Sub-millisecond vehicle registry lookup)

---

## 📈 Mathematical Concepts Applied

- **Grayscale Conversion**: Image matrices are converted from BGR to Grayscale via a weighted dot product based on human perception:
  \[Y = 0.299 \cdot R + 0.587 \cdot G + 0.114 \cdot B\]
- **Bicubic Interpolation**: When upscaling cropped license plates, polynomial interpolation uses weighted averages of a \(4 \times 4\) pixel neighborhood to retain sharp edge definitions.
- **Summed-Area Tables (Integral Images)**: Used by the Haar Cascade classifier to compute features in \(O(1)\) constant time, making detection extremely rapid.
- **Deep Learning Matrices**: Convolutional Neural Networks (CNN) for feature extraction and Long Short-Term Memory (LSTM) recurrent networks for sequence decoding.

---

## 🚦 Societal Impact & Applications

### 1. Smart Traffic Systems & Congestion Management
- **Automatic Toll Collection**: Seamlessly scans license plates to charge tolls without requiring vehicles to come to a complete halt, reducing congestion and greenhouse gas emissions.
- **Speed & Red-Light Enforcement**: Integrates with traffic cameras to capture license plates of speed limit violators or red-light runners automatically.

### 2. Traffic Law Enforcement & Public Safety
- **Stolen Vehicle Tracking**: Instantly alerts police officers when a plate scanned by surveillance cameras matches a flagged entry in the database.
- **Uninsured or Expired Registration Detection**: Automates compliance checks by linking detected plates to state registries to flag vehicles operating without active insurance or valid fitness certificates.

### 3. Secure Parking & Access Control
- **Smart Parking Lots**: Automates gate entry and exit logs, tracks duration of stay, and secures private residential/commercial parking zones without manual ticketing.

---

## 🚀 How to Use the System

1. **Start the System**: Follow the installation guide below to run the server. Open `http://127.0.0.1:5001` in your web browser.
2. **Upload an Image**: Drag and drop or browse to upload an image of a vehicle (JPEG/PNG).
3. **Automatic Detection**: The system processes the image and highlights the detected plate with a bounding box on the screen.
4. **Instant Details**: The right panel displays the cropped plate, OCR confidence, recognized text, matching database record (Owner Name, Vehicle Model, Status), or flags the vehicle if it is unregistered.

---

## ⚙️ Setup & Local Installation

1. **Clone the Repository**
   ```bash
   git clone https://github.com/Srisai27-07/ANPR_Project.git
   cd ANPR_Project
   ```

2. **Create a Virtual Environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # On Windows: .venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install flask opencv-python-headless numpy easyocr
   ```

4. **Run the Application**
   ```bash
   python app.py
   ```

---

## 🔮 Future Scope

- **Real-Time Video Stream Support**: Integrating WebRTC or RTSP protocols to process continuous video streams from CCTV cameras instead of static images.
- **Fuzzy Database Matching**: Implementing Levenshtein Distance algorithms to allow partial matches when plate characters are partially obscured or damaged.
- **Deep Learning YOLO Integration**: Replacing the Haar Cascade classifier with a custom-trained YOLOv8/v10 object detection model for robust multi-angle, multi-plate detection under challenging lighting conditions.
- **Edge Deployment**: Compiling the model pipeline to run on resource-constrained edge hardware such as Raspberry Pi or NVIDIA Jetson Nano for standalone field deployment.

---

## 📄 License

This project was developed for academic and first-year portfolio purposes. Feel free to use and modify it!
