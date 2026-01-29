from flask import Flask, render_template, send_from_directory
from flask_cors import CORS
import os
import sys
import joblib

# Setup paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)

sys.path.append(os.path.join(SCRIPT_DIR, 'services'))
sys.path.append(os.path.join(SCRIPT_DIR, 'database'))
sys.path.append(os.path.join(SCRIPT_DIR, 'routes'))
sys.path.append(os.path.join(BASE_DIR, 'ml', 'features'))

from forensic_api import forensic_bp
from history import history_bp

app = Flask(__name__, 
            static_folder=os.path.join(BASE_DIR, 'frontend', 'dist'), 
            static_url_path='/',
            template_folder=os.path.join(BASE_DIR, 'frontend', 'dist'))
CORS(app)

# Configuration
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Load model and attach to app
MODEL_PATH = os.path.join(BASE_DIR, 'ml', 'model', 'forensic_model.pkl')
try:
    app.forensic_model = joblib.load(MODEL_PATH)
    print(f"✅ Model loaded successfully from {MODEL_PATH}")
except Exception as e:
    print(f"❌ Error loading model: {e}")
    app.forensic_model = None

# Register Blueprints
app.register_blueprint(forensic_bp)
app.register_blueprint(history_bp)

@app.route('/health')
def health():
    return {"status": "ok", "model_loaded": app.forensic_model is not None}

@app.route('/uploads/<path:filename>')
def serve_upload(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# Serve Frontend
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    if path != "" and os.path.exists(app.static_folder + '/' + path):
        return send_from_directory(app.static_folder, path)
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
