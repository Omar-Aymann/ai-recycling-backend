import tensorflow as tf
import numpy as np
from PIL import Image
import os

class AIClassifier:
    def __init__(self):
        # Load pre-trained MobileNet model
        self.model = tf.keras.applications.MobileNetV2(
            input_shape=(224, 224, 3),
            include_top=True,
            weights='imagenet',
            classes=1000
        )
        
        # Map ImageNet classes to recycling types
        self.type_mapping = {
            'bottle': 'Plastic',
            'can': 'Metal', 
            'paper': 'Paper',
            'cardboard': 'Paper',
            'container': 'Plastic',
            'beverage': 'Plastic',
            'drink': 'Plastic',
            'bottle_cap': 'Plastic',
            'aluminum': 'Metal',
            'tin': 'Metal'
        }
        
        # Brand detection keywords (simple rule-based)
        self.brand_keywords = {
            'Pepsi': ['pepsi', 'pepsi-cola', 'pepsi cola'],
            'Dasani': ['dasani', 'coca-cola', 'coke'],
            'Other': []
        }
    
    def preprocess_image(self, image_path):
        """Preprocess image for MobileNet"""
        try:
            img = Image.open(image_path).convert('RGB')
            img = img.resize((224, 224))
            img_array = np.array(img)
            img_array = np.expand_dims(img_array, axis=0)
            img_array = tf.keras.applications.mobilenet_v2.preprocess_input(img_array)
            return img_array
        except Exception as e:
            raise Exception(f"Error preprocessing image: {str(e)}")
    
    def classify_type(self, image_path):
        """Classify item type using MobileNet"""
        try:
            processed_img = self.preprocess_image(image_path)
            predictions = self.model.predict(processed_img)
            
            # Get top 5 predictions
            top_predictions = tf.keras.applications.mobilenet_v2.decode_predictions(predictions, top=5)[0]
            
            # Find best match for recycling type
            best_type = 'Plastic'  # Default
            best_confidence = 0.0
            
            for _, label, confidence in top_predictions:
                label_lower = label.lower()
                for keyword, item_type in self.type_mapping.items():
                    if keyword in label_lower and confidence > best_confidence:
                        best_type = item_type
                        best_confidence = confidence
                        break
            
            return best_type, float(best_confidence)
        except Exception as e:
            raise Exception(f"Error classifying type: {str(e)}")
    
    def classify_brand(self, image_path):
        """Classify brand using simple rule-based approach"""
        try:
            # For simplicity, we'll use a rule-based approach
            # In a real scenario, you might use OCR or a specialized brand detection model
            
            # Get filename to check for brand indicators
            filename = os.path.basename(image_path).lower()
            
            # Check for brand keywords in filename or use image analysis
            for brand, keywords in self.brand_keywords.items():
                if brand == 'Other':
                    continue
                for keyword in keywords:
                    if keyword in filename:
                        return brand, 0.8  # High confidence for filename match
            
            # Default to 'Other' with medium confidence
            return 'Other', 0.5
        except Exception as e:
            raise Exception(f"Error classifying brand: {str(e)}")
    
    def classify_item(self, image_path):
        """Complete classification of recycling item"""
        try:
            item_type, type_confidence = self.classify_type(image_path)
            brand, brand_confidence = self.classify_brand(image_path)
            
            # Overall confidence is average of type and brand confidence
            overall_confidence = (type_confidence + brand_confidence) / 2
            
            return {
                'item_type': item_type,
                'brand': brand,
                'type_confidence': float(type_confidence),
                'brand_confidence': float(brand_confidence),
                'overall_confidence': float(overall_confidence)
            }
        except Exception as e:
            raise Exception(f"Error in complete classification: {str(e)}")
