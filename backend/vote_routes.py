from flask import Blueprint, request, jsonify
from database import get_db_connection, release_db_connection
from datetime import datetime

vote_bp = Blueprint('vote_routes', __name__)

@vote_bp.route('/check-vote/<voter_id>', methods=['GET'])
def check_vote(voter_id):
    conn = get_db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = conn.cursor()
        
        # Updated to use 'users' table
        cursor.execute("SELECT has_voted FROM users WHERE voter_id = %s", (voter_id,))
        record = cursor.fetchone()
        
        if record:
            return jsonify({"status": "success", "has_voted": record[0]}), 200
        else:
            return jsonify({"error": "Voter not found"}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if cursor:
            cursor.close()
        release_db_connection(conn)


@vote_bp.route('/vote', methods=['POST'])
def cast_vote():
    data = request.json
    voter_id = data.get('voter_id')
    party_id = data.get('party_id')

    if not all([voter_id, party_id]):
        return jsonify({"error": "voter_id and party_id are required"}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = conn.cursor()
        
        # 1. Global voting status check
        cursor.execute("SELECT value FROM system_settings WHERE key = 'voting_enabled'")
        settings = cursor.fetchone()
        if not settings or settings[0].lower() != 'true':
            return jsonify({"error": "Voting is currently disabled by administrator.", "status": "disabled"}), 403

        # 2. Verify voter has not voted (Updated to 'users' table)
        cursor.execute("SELECT has_voted FROM users WHERE voter_id = %s", (voter_id,))
        record = cursor.fetchone()
        
        if not record:
            return jsonify({"error": "Voter ID not registered"}), 404
            
        if record[0] is True:
            return jsonify({"error": "Double voting attempt detected", "status": "denied"}), 403
            
        # 3. Verify party exists
        cursor.execute("SELECT party_id FROM parties WHERE party_id = %s", (party_id,))
        if not cursor.fetchone():
            return jsonify({"error": "Invalid party ID"}), 400

        # 4. Insert record into votes
        cursor.execute(
            "INSERT INTO votes (voter_id, party_id, casted_at) VALUES (%s, %s, %s)",
            (voter_id, party_id, datetime.now())
        )
        
        # 5. Update users.has_voted = true & voted_at timestamp
        cursor.execute(
            "UPDATE users SET has_voted = True, voted_at = %s WHERE voter_id = %s",
            (datetime.now(), voter_id)
        )

        conn.commit()
        return jsonify({"status": "success", "message": "Vote successfully cast"}), 200

    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500
    finally:
        if cursor:
            cursor.close()
        release_db_connection(conn)


@vote_bp.route('/candidates', methods=['GET'])
def get_candidates():
    conn = get_db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = conn.cursor()
        
        cursor.execute("SELECT party_id, party_name, candidate_name FROM parties")
        records = cursor.fetchall()
        
        candidates = []
        for record in records:
            candidates.append({
                "party_id": record[0],
                "party_name": record[1],
                "candidate_name": record[2]
            })
            
        return jsonify({"status": "success", "candidates": candidates}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if cursor:
            cursor.close()
        release_db_connection(conn)
