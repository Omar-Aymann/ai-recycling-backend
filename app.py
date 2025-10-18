from flask import Flask
from flask_cors import CORS
from database import db
import os

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///recycling.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Initialize extensions
db.init_app(app)
CORS(app)

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Import models (needed for SQLAlchemy to recognize them)
from models.recycling_item import RecyclingItem

# Register blueprints
from controllers.recycling_controller import recycling_bp
app.register_blueprint(recycling_bp, url_prefix='/api')

@app.route('/')
def index():
    return {
        'message': 'Smart Recycling Dashboard API',
        'version': '1.0.0',
        'endpoints': {
            'upload': 'POST /api/upload',
            'list_items': 'GET /api/items',
            'get_item': 'GET /api/items/<id>',
            'statistics': 'GET /api/statistics'
        }
    }

@app.route('/health')
def health():
    return {'status': 'healthy', 'message': 'API is running'}

# Create database tables
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
