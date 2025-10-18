from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
import os
from datetime import datetime
from models.recycling_item import RecyclingItem
from services.ai_classifier import AIClassifier
from services.decision_engine import DecisionEngine

recycling_bp = Blueprint('recycling', __name__)

# Initialize services
ai_classifier = AIClassifier()
decision_engine = DecisionEngine()

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@recycling_bp.route('/upload', methods=['POST'])
def upload_image():
    """Upload and process an image for recycling classification"""
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Allowed: png, jpg, jpeg, gif, bmp'}), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{filename}"
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Classify the image
        classification_result = ai_classifier.classify_item(file_path)
        
        # Make decision
        decision_result = decision_engine.make_decision(classification_result)
        
        # Save to database
        recycling_item = RecyclingItem(
            image_path=file_path,
            item_type=classification_result['item_type'],
            brand=classification_result['brand'],
            decision=decision_result['decision'],
            confidence=decision_result['confidence'],
            reasoning=decision_result['reasoning']
        )
        
        from app import db
        db.session.add(recycling_item)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'item_id': recycling_item.id,
            'classification': classification_result,
            'decision': decision_result,
            'image_path': file_path
        }), 201
        
    except Exception as e:
        return jsonify({'error': f'Processing failed: {str(e)}'}), 500

@recycling_bp.route('/items', methods=['GET'])
def list_items():
    """Get list of all processed recycling items"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        from app import db
        items = RecyclingItem.query.paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'success': True,
            'items': [item.to_dict() for item in items.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': items.total,
                'pages': items.pages,
                'has_next': items.has_next,
                'has_prev': items.has_prev
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to retrieve items: {str(e)}'}), 500

@recycling_bp.route('/items/<int:item_id>', methods=['GET'])
def get_item(item_id):
    """Get specific recycling item by ID"""
    try:
        from app import db
        item = RecyclingItem.query.get_or_404(item_id)
        
        return jsonify({
            'success': True,
            'item': item.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to retrieve item: {str(e)}'}), 500

@recycling_bp.route('/statistics', methods=['GET'])
def get_statistics():
    """Get recycling statistics"""
    try:
        from app import db
        
        # Basic counts
        total_items = RecyclingItem.query.count()
        accepted_items = RecyclingItem.query.filter_by(decision='Accept').count()
        rejected_items = RecyclingItem.query.filter_by(decision='Reject').count()
        
        # Type breakdown
        type_stats = db.session.query(
            RecyclingItem.item_type,
            db.func.count(RecyclingItem.id).label('count')
        ).group_by(RecyclingItem.item_type).all()
        
        # Brand breakdown
        brand_stats = db.session.query(
            RecyclingItem.brand,
            db.func.count(RecyclingItem.id).label('count')
        ).group_by(RecyclingItem.brand).all()
        
        # Decision breakdown
        decision_stats = db.session.query(
            RecyclingItem.decision,
            db.func.count(RecyclingItem.id).label('count')
        ).group_by(RecyclingItem.decision).all()
        
        # Average confidence
        avg_confidence = db.session.query(
            db.func.avg(RecyclingItem.confidence)
        ).scalar() or 0
        
        return jsonify({
            'success': True,
            'statistics': {
                'total_items': total_items,
                'accepted_items': accepted_items,
                'rejected_items': rejected_items,
                'acceptance_rate': (accepted_items / total_items * 100) if total_items > 0 else 0,
                'average_confidence': round(avg_confidence, 3),
                'type_breakdown': {item_type: count for item_type, count in type_stats},
                'brand_breakdown': {brand: count for brand, count in brand_stats},
                'decision_breakdown': {decision: count for decision, count in decision_stats}
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to retrieve statistics: {str(e)}'}), 500
