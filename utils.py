import face_recognition
import cv2
import pytesseract
import os

def extract_cnic_info(image_path):
    """Return first 13-digit numeric string found in OCR output."""
    img = cv2.imread(image_path)
    if img is None:
        return {"cnic_number": None}
    text = pytesseract.image_to_string(img)
    cnic = None
    for token in text.split():
        digits = ''.join([c for c in token if c.isdigit()])
        if len(digits) == 13:
            cnic = digits
            break
    return {"cnic_number": cnic}

def verify_face(cnic_photo_path, live_photo_path, tolerance=0.6):
    """Compare two image files. Return True if same person, False otherwise."""
    try:
        # Load images
        img1 = face_recognition.load_image_file(cnic_photo_path)
        img2 = face_recognition.load_image_file(live_photo_path)

        # Get face encodings
        enc1 = face_recognition.face_encodings(img1)
        enc2 = face_recognition.face_encodings(img2)

        if len(enc1) == 0 or len(enc2) == 0:
            return False  # face not detected in one of the images

        # Compare first face found in each
        match = face_recognition.compare_faces([enc1[0]], enc2[0], tolerance=tolerance)
        return bool(match[0])
    except Exception as e:
        print("Face verify error:", e)
        return False

def delete_file(path):
    if path and os.path.exists(path):
        os.remove(path)
