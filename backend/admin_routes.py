from flask import Blueprint, request, jsonify, current_app
from database import get_db_connection, release_db_connection
import bcrypt
import jwt
import datetime
from functools import wraps

admin_bp = Blueprint('admin_routes', __name__)

# Helper for Token verification
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
        try:
            # Remove "Bearer " if present
            if token.startswith("Bearer "):
                token = token[7:]
            data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=["HS256"])
            if data.get('role') != 'admin':
                return jsonify({'message': 'Admin access required!'}), 403
        except Exception as e:
            return jsonify({'message': f'Token is invalid: {str(e)}'}), 401
        return f(*args, **kwargs)
    return decorated

@admin_bp.route('/login', methods=['POST'])
def admin_login():
    print(">>> ADMIN LOGIN FUNCTION HIT")
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if not data or not username or not password:
        return jsonify({'message': 'Username and password are required'}), 400

    conn = None
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({'message': 'Database connection failed'}), 500
            
        cursor = conn.cursor()
        cursor.execute("SELECT password_hash, role, voter_id FROM users WHERE LOWER(username) = LOWER(%s)", (username,))
        user = cursor.fetchone()
        
        if user:
            stored_hash = user[0]
            
            # DEBUG: Remove this in production
            print(f">>> LOGIN DEBUG: Username={username}, Hash_Len={len(stored_hash)}, Hash_Type={type(stored_hash)}")
            
            if isinstance(stored_hash, str):
                stored_hash = stored_hash.strip()
                hash_bytes = stored_hash.encode('utf-8')
            else:
                hash_bytes = stored_hash
            
            # Ensure both are bytes for bcrypt.checkpw and strip any hidden whitespace
            password_bytes = password.encode('utf-8')
            
            if bcrypt.checkpw(password_bytes, hash_bytes):
                token = jwt.encode({
                    'user': username,
                    'role': user[1],
                    'voter_id': user[2],
                    'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=2)
                }, current_app.config['SECRET_KEY'], algorithm="HS256")
                
                return jsonify({'status': 'success', 'token': token})
        
        return jsonify({'message': 'Invalid credentials'}), 401
    except Exception as e:
        import traceback
        traceback.print_exc() # Print full error to console
        return jsonify({'message': f'Server internal error: {str(e)}'}), 500
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        if conn:
            release_db_connection(conn)

@admin_bp.route('/users', methods=['GET'])
@token_required
def get_all_users():
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id, full_name, voter_id, role, has_voted FROM users ORDER BY id")
        rows = cursor.fetchall()
        users = []
        for r in rows:
            users.append({
                'id': r[0],
                'name': r[1],
                'voter_id': r[2],
                'role': r[3],
                'has_voted': r[4]
            })
        return jsonify(users)
    finally:
        cursor.close()
        release_db_connection(conn)

@admin_bp.route('/delete-user', methods=['POST'])
@token_required
def delete_user():
    data = request.json
    user_db_id = data.get('user_id')
    
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT voter_id FROM users WHERE id = %s", (user_db_id,))
        user_row = cursor.fetchone()
        if not user_row:
            return jsonify({'message': 'User not found'}), 404
        
        voter_id = user_row[0]
        cursor.execute("DELETE FROM users WHERE id = %s", (user_db_id,))
        conn.commit()
        
        return jsonify({'status': 'success', 'message': f'User {voter_id} deleted successfully'})
    finally:
        cursor.close()
        release_db_connection(conn)


@admin_bp.route('/start-voting', methods=['POST'])
@token_required
def start_voting():
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE system_settings SET value = 'true' WHERE key = 'voting_enabled'")
        conn.commit()
        return jsonify({'status': 'success', 'message': 'Voting process started.'})
    finally:
        cursor.close()
        release_db_connection(conn)

@admin_bp.route('/stop-voting', methods=['POST'])
@token_required
def stop_voting():
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE system_settings SET value = 'false' WHERE key = 'voting_enabled'")
        conn.commit()
        return jsonify({'status': 'success', 'message': 'Voting process stopped.'})
    finally:
        cursor.close()
        release_db_connection(conn)

@admin_bp.route('/results', methods=['GET'])
@token_required
def get_results():
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.candidate_name, p.party_name, COUNT(v.vote_id) as vote_count
            FROM parties p
            LEFT JOIN votes v ON p.party_id = v.party_id
            GROUP BY p.party_id, p.candidate_name, p.party_name
            ORDER BY vote_count DESC
        """)
        rows = cursor.fetchall()
        results = []
        for r in rows:
            results.append({
                'candidate': r[0],
                'party': r[1],
                'votes': r[2]
            })
        return jsonify(results)
    finally:
        cursor.close()
        release_db_connection(conn)
