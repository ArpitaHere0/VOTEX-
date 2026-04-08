from flask import Blueprint, request, jsonify
from database import get_db_connection, release_db_connection
from face_auth import verify_face, extract_face_embedding
from datetime import datetime

auth_bp = Blueprint('auth_routes', __name__)

# ─────────────────────────────────────────────
# STEP-BY-STEP REGISTRATION ENDPOINTS
# ─────────────────────────────────────────────

@auth_bp.route('/register-user', methods=['POST'])
def register_user():
    """Step 1: Save voter personal details only."""
    data = request.json
    voter_id = data.get('voter_id', '').strip()
    full_name = data.get('full_name', '').strip()
    age = data.get('age')
    gender = data.get('gender', '').strip()

    if not all([voter_id, full_name, age, gender]):
        return jsonify({"error": "All fields (voter_id, full_name, age, gender) are required"}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = conn.cursor()
        # Check if voter already exists
        cursor.execute("SELECT voter_id FROM users WHERE voter_id = %s", (voter_id,))
        if cursor.fetchone():
            return jsonify({"error": "Voter ID already registered. Use a different Voter ID."}), 409

        cursor.execute(
            "INSERT INTO users (voter_id, full_name, age, gender, role) VALUES (%s, %s, %s, %s, 'user')",
            (voter_id, full_name, age, gender)
        )
        conn.commit()
        return jsonify({"status": "success", "message": "Voter details saved. Proceed to face capture."}), 201

    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        release_db_connection(conn)


@auth_bp.route('/register-face', methods=['POST'])
def register_face_step():
    """Step 2: Capture face and store embedding linked to voter_id."""
    data = request.json
    voter_id = data.get('voter_id', '').strip()
    face_image_base64 = data.get('face_image_base64')

    if not voter_id or not face_image_base64:
        return jsonify({"error": "voter_id and face_image_base64 are required"}), 400

    # Extract embedding
    face_embedding = extract_face_embedding(face_image_base64)
    if face_embedding is None:
        return jsonify({"error": "No face detected. Ensure face is clearly visible and try again."}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = conn.cursor()

        # Verify voter exists (must have completed step 1)
        cursor.execute("SELECT voter_id FROM users WHERE voter_id = %s", (voter_id,))
        if not cursor.fetchone():
            return jsonify({"error": "Voter not found. Please complete Step 1 first."}), 404

        # Upsert face embedding (allow re-capture)
        cursor.execute("SELECT id FROM face_embeddings WHERE voter_id = %s", (voter_id,))
        existing = cursor.fetchone()
        if existing:
            cursor.execute(
                "UPDATE face_embeddings SET embedding = %s, created_at = %s WHERE voter_id = %s",
                (face_embedding, datetime.now(), voter_id)
            )
        else:
            cursor.execute(
                "INSERT INTO face_embeddings (voter_id, embedding, created_at) VALUES (%s, %s, %s)",
                (voter_id, face_embedding, datetime.now())
            )

        conn.commit()
        return jsonify({"status": "success", "message": "Face embedding stored. Registration complete!"}), 201

    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        release_db_connection(conn)





@auth_bp.route('/register', methods=['POST'])
def register_voter():
    data = request.json
    voter_id = data.get('voter_id')
    face_image_base64 = data.get('face_image_base64')
    face_embedding = data.get('face_embedding') # Optional mock array fallback
    fingerprint_id = data.get('fingerprint_id')
    full_name = data.get('full_name')
    age = data.get('age')
    gender = data.get('gender')

    # If base64 image is provided, extract real embedding
    if face_image_base64:
        extracted = extract_face_embedding(face_image_base64)
        if extracted is None:
            return jsonify({"error": "Failed to extract face embedding. Ensure face is clearly visible."}), 400
        face_embedding = extracted

    if not all([voter_id, face_embedding]):
        return jsonify({"error": "Missing required fields (voter_id or valid face image)"}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = conn.cursor()
        
        # Check if voter_id already exists in voting_status to prevent duplicate registration
        cursor.execute("SELECT voter_id FROM voting_status WHERE voter_id = %s", (voter_id,))
        if cursor.fetchone():
            return jsonify({"error": "Voter ID already registered"}), 400

        # Store in face_embeddings
        cursor.execute(
            "INSERT INTO face_embeddings (voter_id, embedding, created_at) VALUES (%s, %s, %s)",
            (voter_id, face_embedding, datetime.now())
        )
        print(f">>> DEBUG: Saved new embedding for Voter {voter_id} (Sample: {face_embedding[:3]}...)")


        # Insert into voting_status with has_voted=false along with extra details
        cursor.execute(
            "INSERT INTO voting_status (voter_id, full_name, age, gender, has_voted) VALUES (%s, %s, %s, %s, %s)",
            (voter_id, full_name, age, gender, False)
        )

        conn.commit()
        return jsonify({"status": "success", "message": "Voter registered successfully"}), 201

    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500
    finally:
        if cursor:
            cursor.close()
        release_db_connection(conn)


@auth_bp.route('/face-auth', methods=['POST'])
def face_auth():
    data = request.json
    captured_image_base64 = data.get('captured_face_image')
    captured_embedding = data.get('captured_face_embedding') # Mock array fallback

    if captured_image_base64:
        extracted = extract_face_embedding(captured_image_base64)
        if extracted is None:
            return jsonify({"error": "Failed to extract face embedding. Ensure face is clearly visible."}), 400
        captured_embedding = extracted

    if not captured_embedding:
        return jsonify({"error": "Face data is required"}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = conn.cursor()
        
        # Fetch all embeddings to compare
        cursor.execute("SELECT voter_id, embedding FROM face_embeddings")
        records = cursor.fetchall()
        
        best_match_voter_id = None
        min_distance = float('inf')
        
        for record in records:
            voter_id = record[0]
            stored_embedding = record[1]
            
            is_match, distance = verify_face(stored_embedding, captured_embedding, threshold=0.5)
            print(f">>> DEBUG: Comparing face with Voter ID {voter_id}. Distance: {distance:.4f}")
            
            if is_match and distance < min_distance:
                best_match_voter_id = voter_id
                min_distance = distance
        
        status = "success" if best_match_voter_id else "denied"
        
        # Log attempt
        # If denied, voter_id is NULL. Depending on DB schema, voter_id might need to be VARCHAR.
        log_voter_id = str(best_match_voter_id) if best_match_voter_id else "UNKNOWN"
        remarks = "Face authentication passed" if status == "success" else "Face not recognized"
        
        cursor.execute(
            "INSERT INTO authentication_logs (voter_id, attempt_time, status, distance, remarks) VALUES (%s, %s, %s, %s, %s)",
            (log_voter_id, datetime.now(), status, float(min_distance) if min_distance != float('inf') else None, remarks)
        )
        conn.commit()
        
        if status == "success":
            return jsonify({"status": "success", "voter_id": best_match_voter_id}), 200
        else:
            return jsonify({"status": "denied"}), 401

    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500
    finally:
        if cursor:
            cursor.close()
        release_db_connection(conn)


@auth_bp.route('/fingerprint-enroll', methods=['POST'])
def fingerprint_enroll():
    return jsonify({"error": "Fingerprint functionality removed. Please use Face Recognition."}), 410

@auth_bp.route('/fingerprint-auth', methods=['POST'])
def fingerprint_auth():
    return jsonify({"error": "Fingerprint functionality removed. Please use Face Recognition."}), 410


