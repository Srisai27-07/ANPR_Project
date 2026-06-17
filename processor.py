import cv2
import numpy as np
import easyocr
import re
import os

# Initialize EasyOCR reader once to save loading time
# GPU=False is safer for general compatibility, but it will be slower
try:
    reader = easyocr.Reader(['en'], gpu=False)
except Exception as e:
    print(f"Failed to initialize EasyOCR: {e}")
    reader = None

def degrade_image(input_path, output_path):
    # We no longer strictly need this for user uploads, but keep it for completeness
    img = cv2.imread(input_path)
    if img is None:
        return False
    cv2.imwrite(output_path, img)
    return True

plate_cascade = cv2.CascadeClassifier('haarcascade_russian_plate_number.xml')

def crop_and_enhance(img):
    """
    Finds the license plate and crops it. 
    Returns a clean, upscaled color ROI since Deep Learning models (EasyOCR) 
    work best on natural image data rather than heavily filtered/binarized images.
    """
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # 1. Try Haar Cascade first (Fast)
    # Relaxed minNeighbors to catch more plates
    if not plate_cascade.empty():
        plates = plate_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=3)
        
        if len(plates) > 0:
            # Get the largest plate
            plates = sorted(plates, key=lambda x: x[2]*x[3], reverse=True)
            x, y, w, h = plates[0]
            
            # Add generous padding so edge letters aren't cut off
            padding_y = int(h * 0.2)
            padding_x = int(w * 0.25)
            
            y1 = max(0, y - padding_y)
            y2 = min(img.shape[0], y + h + padding_y)
            x1 = max(0, x - padding_x)
            x2 = min(img.shape[1], x + w + padding_x)
            
            # Crop from the ORIGINAL COLOR IMAGE
            plate_roi = img[y1:y2, x1:x2]
            return cv2.resize(plate_roi, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)

    # 2. Fallback: Use EasyOCR as a text detector if Haar fails (Slower but highly accurate)
    if reader is not None:
         results = reader.readtext(img)
         best_box = None
         best_score = -1
         
         # Look for text that matches Indian plate formats
         indian_states = ['DL', 'MH', 'KA', 'TN', 'UP', 'MP', 'GJ', 'RJ', 'HR', 'KL', 'AP', 'TS', 'WB', 'CH', 'UK', 'OD', 'PB', 'CG', 'JH', 'BR', 'AS']
         
         for bbox, text, conf in results:
             cleaned = re.sub(r'[^A-Z0-9]', '', text.upper())
             if len(cleaned) >= 6:
                 score = conf
                 # Massive boost if it starts with a valid state code
                 if cleaned[:2] in indian_states:
                     score += 100.0
                     
                 if score > best_score:
                     best_score = score
                     best_box = bbox
                     
         if best_box is not None:
             # Extract bounding box coordinates
             xs = [p[0] for p in best_box]
             ys = [p[1] for p in best_box]
             x, y = int(min(xs)), int(min(ys))
             w, h = int(max(xs) - x), int(max(ys) - y)
             
             # Add massive padding since EasyOCR bounds tightly around text
             padding_y = int(h * 0.6)
             padding_x = int(w * 0.3)
             
             y1 = max(0, y - padding_y)
             y2 = min(img.shape[0], y + h + padding_y)
             x1 = max(0, x - padding_x)
             x2 = min(img.shape[1], x + w + padding_x)
             
             plate_roi = img[y1:y2, x1:x2]
             return cv2.resize(plate_roi, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)
             
    # 3. Absolute Fallback
    return cv2.resize(img, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)

def enhance_image(input_path, output_path):
    """
    Enhance the image for better OCR reading by cropping to the plate first.
    """
    img = cv2.imread(input_path)
    if img is None:
        return False

    processed = crop_and_enhance(img)

    # Save the enhanced/cropped image
    cv2.imwrite(output_path, processed)
    return True

def clean_plate_text(text):
    """
    Remove non-alphanumeric characters and auto-correct common OCR mistakes
    based on the standard Indian vehicle number plate format.
    """
    # Keep only uppercase letters and numbers
    cleaned = re.sub(r'[^A-Z0-9]', '', text.upper())
    
    # Auto-correct common OCR errors based on typical Indian plate structure
    if len(cleaned) >= 8:
        chars = list(cleaned)
        
        # 1. First two characters are the State Code (must be letters)
        for i in range(2):
            if chars[i] == '0': chars[i] = 'O'
            if chars[i] == '1': chars[i] = 'I'
            if chars[i] == '8': chars[i] = 'B'
            if chars[i] == '5': chars[i] = 'S'
            
        # Special case: Delhi plates (DL) are very commonly misread as OL or 0L
        if ''.join(chars[:2]) == 'OL':
            chars[0] = 'D'
            
        # 2. Last four characters are the vehicle number (must be numbers)
        for i in range(max(0, len(chars) - 4), len(chars)):
            if chars[i] == 'O': chars[i] = '0'
            if chars[i] == 'D': chars[i] = '0'
            if chars[i] == 'I': chars[i] = '1'
            if chars[i] == 'L': chars[i] = '1'
            if chars[i] == 'B': chars[i] = '8'
            if chars[i] == 'S': chars[i] = '5'
            if chars[i] == 'Z': chars[i] = '2'
            if chars[i] == 'G': chars[i] = '6'
            if chars[i] == 'A': chars[i] = '4'
            if chars[i] == 'E': chars[i] = '8'
            if chars[i] == 'T': chars[i] = '1'
            
        cleaned = ''.join(chars)
        
    return cleaned

def read_plate(image_path, pre_crop=False):
    """
    Use EasyOCR to extract text from the image.
    Returns: (cleaned_text, confidence)
    """
    if reader is None:
        return None, 0.0

    if pre_crop:
        img = cv2.imread(image_path)
        if img is not None:
            img_to_read = crop_and_enhance(img)
        else:
            img_to_read = image_path
    else:
        img_to_read = image_path

    # readtext returns a list of tuples: (bbox, text, confidence)
    results = reader.readtext(img_to_read)
    
    if not results:
        return None, 0.0

    # Filter out very short texts which might be logos or artifacts
    valid_results = [r for r in results if len(clean_plate_text(r[1])) >= 4]
    
    if not valid_results:
        # Fallback to the highest confidence result if all are short
        best_result = max(results, key=lambda x: x[2])
    else:
        # Get the result with the highest confidence among valid lengths
        best_result = max(valid_results, key=lambda x: x[2])

    text = best_result[1]
    confidence = best_result[2] * 100 # Convert to percentage

    cleaned_text = clean_plate_text(text)
    
    return cleaned_text, confidence

