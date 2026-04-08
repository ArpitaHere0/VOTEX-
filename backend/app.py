from flask import Flask, jsonify, render_template, request
from flask_cors import CORS
from database import init_db
from auth_routes import auth_bp
from vote_routes import vote_bp
import os

# Suppress TensorFlow GPU and info warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

app = Flask(__name__, template_folder='../frontend/templates', static_folder='../frontend/static')
app.config['SERIAL_PORT'] = os.getenv('SERIAL_PORT')
app.config['BAUD_RATE'] = int(os.getenv('BAUD_RATE', '9600'))

# Enable Cross-Origin Resource Sharing for API accessibility from frontend
CORS(app)

# Register API blueprints
from admin_routes import admin_bp
app.config['SECRET_KEY'] = 'votex_secure_admin_v0.1' # In production, use env var
app.register_blueprint(auth_bp, url_prefix='/api')
app.register_blueprint(vote_bp, url_prefix='/api')
app.register_blueprint(admin_bp, url_prefix='/api/admin')

# Routes to serve frontend pages
# Assuming HTML templates are directly in the templates/ folder
# and static assets in static/

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/index.html')
def index_page():
    return render_template('index.html')

@app.route('/register.html')
def register():
    return render_template('register.html')

@app.route('/register_face.html')
def register_face():
    return render_template('register_face.html')


@app.route('/registration_success.html')
def registration_success():
    return render_template('registration_success.html')

@app.route('/authenticate.html')
def authenticate_legacy():
    return render_template('auth_face.html')

@app.route('/auth_face.html')
def auth_face():
    return render_template('auth_face.html')


@app.route('/vote.html')
def vote():
    return render_template('vote.html')

@app.route('/admin_login.html')
def admin_login_page():
    return render_template('admin_login.html')

@app.route('/admin_dashboard.html')
def admin_dashboard_page():
    return render_template('admin_dashboard.html')

@app.route('/success.html')
def success():
    return render_template('success.html')

# Global error handler for 404s returning JSON vs HTML depending on request
@app.errorhandler(404)
def not_found(error):
    if request.path.startswith('/api/'):
        return jsonify({"error": "API route not found"}), 404
    return "Page not found", 404

if __name__ == '__main__':
    # Initialize database and hardware (handling both single-process and reloader modes)
    if not app.debug or os.environ.get('WERKZEUG_RUN_MAIN') == 'true':
        init_db()
        
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)