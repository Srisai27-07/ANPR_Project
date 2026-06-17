from flask import Flask, render_template, jsonify, send_from_directory, request
import os
import shutil
import database
import processor

app = Flask(__name__, static_folder='static', template_folder='templates')

DEGRADED_PATH = 'static/images/current_degraded.jpg'
ENHANCED_PATH = 'static/images/current_enhanced.jpg'

# Ensure images dir exists
os.makedirs('static/images', exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/get_all_plates')
def get_all_plates():
    conn = __import__('sqlite3').connect(database.DB_PATH)
    conn.row_factory = __import__('sqlite3').Row
    c = conn.cursor()
    c.execute('SELECT * FROM plates ORDER BY id')
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return jsonify(rows)

@app.route('/api/get_test_image')
def get_test_image():
    # Deprecated for new UI, keeping for backward compatibility if needed
    return jsonify({"error": "Use the manual upload feature in PlateGuard Pro."}), 400

@app.route('/api/upload_image', methods=['POST'])
def upload_image():
    if 'image' not in request.files:
        return jsonify({"error": "No image file provided."}), 400

    file = request.files['image']
    if file.filename == '':
        return jsonify({"error": "No file selected."}), 400

    # Save user uploaded file
    file.save(DEGRADED_PATH)
    return jsonify({
        "degraded_url": f"/{DEGRADED_PATH}?t={os.path.getmtime(DEGRADED_PATH)}"
    })

@app.route('/api/enhance_image', methods=['POST'])
def enhance_image():
    if not os.path.exists(DEGRADED_PATH):
         return jsonify({"error": "No source image found. Please upload first."}), 400
         
    success = processor.enhance_image(DEGRADED_PATH, ENHANCED_PATH)
    if not success:
         return jsonify({"error": "Failed to enhance image."}), 500
         
    return jsonify({
        "enhanced_url": f"/{ENHANCED_PATH}?t={os.path.getmtime(ENHANCED_PATH)}"
    })

MATCH_THRESHOLD = 15.0  # Minimum OCR confidence to consider a read "successful"

@app.route('/api/verify_image', methods=['POST'])
def verify_image():
    if not os.path.exists(ENHANCED_PATH):
        return jsonify({"error": "No enhanced image found. Enhance the image first."}), 400

    # 1. Read the plate text using EasyOCR
    plate_text, confidence = processor.read_plate(ENHANCED_PATH)

    if not plate_text:
        return jsonify({
            "status": "not_found",
            "confidence": confidence,
            "plate_text": "UNREADABLE",
            "message": "OCR failed to find any text."
        })

    # 2. Check the database for this plate number
    # We check the database regardless of confidence because an exact match is the ultimate proof
    info = database.get_plate_info_by_number(plate_text)
    
    if info:
        return jsonify({
            "status": "found",
            "confidence": 100.0,  # Boost confidence to 100% on a verified database match
            "plate_text": plate_text,
            "data": {
                "owner_name": info['owner_name'],
                "vehicle_model": info['vehicle_model']
            }
        })
    elif confidence < MATCH_THRESHOLD:
        # If no match and confidence is low, it probably misread it
        return jsonify({
            "status": "not_found",
            "confidence": confidence,
            "plate_text": plate_text,
            "message": "OCR failed to read plate clearly."
        })
    else:
        # If no match but confidence is high, it's an unregistered vehicle
        return jsonify({
            "status": "not_found",
            "confidence": confidence,
            "plate_text": plate_text,
            "message": "Vehicle not found in registry."
        })

if __name__ == '__main__':
    app.run(debug=True, port=5001)
