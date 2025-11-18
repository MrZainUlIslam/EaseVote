from flask import Flask, request, jsonify
from flask_cors import CORS
from utils import extract_cnic_info, verify_face, delete_file
from database import get_connection
import os
import uuid
from werkzeug.utils import secure_filename
from datetime import datetime

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------- /api/verify-cnic ----------
# Receive a form-data file field named 'file'
@app.route("/api/verify-cnic", methods=["POST"])
def api_verify_cnic():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    f = request.files["file"]
    filename = secure_filename(f.filename) or f"{uuid.uuid4()}.jpg"
    path = os.path.join(UPLOAD_FOLDER, f"cnic_{int(datetime.now().timestamp())}_{filename}")
    f.save(path)

    # OCR
    info = extract_cnic_info(path)
    cnic = info.get("cnic_number")
    if not cnic:
        delete_file(path)
        return jsonify({"found": False}), 200

    # Query DB for existing voter by identity_number
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM voters WHERE identity_number = %s", (cnic,))
    voter = cursor.fetchone()

    if voter:
        # return existing record
        return jsonify({
            "found": True,
            "alreadyVoted": bool(voter.get("has_voted", 0)),
            "userId": voter["voter_id"],
            "profile_image_url": voter.get("profile_image_url") or ""
        }), 200
    else:
        # Insert minimal record and store uploaded image path as profile_image_url
        cursor.execute(
            "INSERT INTO voters (name, father_name, gender, country_of_stay, identity_number, date_of_birth, date_of_issue, date_of_expiry, profile_image_url, has_voted) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            ("Unknown", "Unknown", None, None, cnic, "1970-01-01", "1970-01-01", "2099-01-01", path, 0)
        )
        conn.commit()
        new_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return jsonify({"found": True, "alreadyVoted": False, "userId": new_id, "profile_image_url": path}), 200

# ---------- /api/verify-face ----------
# Receive form-data 'file' (live photo) and form field userId (voter_id or identity number)
@app.route("/api/verify-face", methods=["POST"])
def api_verify_face():
    if "file" not in request.files or "userId" not in request.form:
        return jsonify({"error": "Missing file or userId"}), 400
    userId = request.form["userId"]
    f = request.files["file"]
    filename = secure_filename(f.filename) or f"{uuid.uuid4()}.jpg"
    live_path = os.path.join(UPLOAD_FOLDER, f"live_{int(datetime.now().timestamp())}_{filename}")
    f.save(live_path)

    # Get profile_image_url from DB (userId may be voter_id)
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM voters WHERE voter_id = %s", (userId,))
    voter = cursor.fetchone()
    cursor.close()
    conn.close()

    if not voter:
        delete_file(live_path)
        return jsonify({"match": False, "error": "User not found"}), 200

    profile_path = voter.get("profile_image_url")
    if not profile_path:
        delete_file(live_path)
        return jsonify({"match": False, "error": "No profile image available"}), 200

    match = verify_face(profile_path, live_path)
    delete_file(live_path)
    return jsonify({"match": bool(match)}), 200

# ---------- /api/submit-vote ----------
# JSON body: { "userId": <voter_id>, "candidate": "A" }
@app.route("/api/submit-vote", methods=["POST"])
def api_submit_vote():
    data = request.get_json() or {}
    user_id = data.get("userId")
    candidate = data.get("candidate")
    if not user_id or not candidate:
        return jsonify({"success": False, "message": "Missing userId or candidate"}), 400

    conn = get_connection()
    cursor = conn.cursor()
    # check voter exists and not voted
    cursor.execute("SELECT has_voted, name, father_name FROM voters WHERE voter_id = %s", (user_id,))
    row = cursor.fetchone()
    if not row:
        cursor.close(); conn.close()
        return jsonify({"success": False, "message": "Voter not found"}), 400
    has_voted = row[0]
    full_name = row[1]
    father_name = row[2]
    if has_voted:
        cursor.close(); conn.close()
        return jsonify({"success": False, "message": "Already voted"}), 400

    try:
        cursor.execute("UPDATE vote_summary SET total_votes = total_votes + 1 WHERE candidate_code = %s", (candidate,))
        cursor.execute("UPDATE voters SET has_voted = 1 WHERE voter_id = %s", (user_id,))
        cursor.execute("INSERT INTO vote_records (voter_id, full_name, father_name, candidate_code) VALUES (%s,%s,%s,%s)",
                       (user_id, full_name, father_name, candidate))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"success": True}), 200
    except Exception as e:
        conn.rollback()
        cursor.close()
        conn.close()
        return jsonify({"success": False, "message": "Database error"}), 500

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)))
