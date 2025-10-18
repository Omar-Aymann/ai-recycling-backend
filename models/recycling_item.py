from datetime import datetime
from database import db

class RecyclingItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    image_path = db.Column(db.String(255), nullable=False)
    item_type = db.Column(db.String(50), nullable=False)  # Plastic, Metal, Paper
    brand = db.Column(db.String(50), nullable=False)  # Pepsi, Dasani, Other
    decision = db.Column(db.String(20), nullable=False)  # Accept, Reject
    confidence = db.Column(db.Float, nullable=False)
    reasoning = db.Column(db.Text, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'image_path': self.image_path,
            'item_type': self.item_type,
            'brand': self.brand,
            'decision': self.decision,
            'confidence': self.confidence,
            'reasoning': self.reasoning,
            'timestamp': self.timestamp.isoformat()
        }
