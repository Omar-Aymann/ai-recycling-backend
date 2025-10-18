class DecisionEngine:
    def __init__(self, confidence_threshold=0.8):
        self.confidence_threshold = confidence_threshold
    
    def make_decision(self, classification_result):
        """Make accept/reject decision based on confidence threshold"""
        overall_confidence = classification_result['overall_confidence']
        
        decision = "Accept" if overall_confidence >= self.confidence_threshold else "Reject"
        
        reasoning = self._generate_reasoning(classification_result, decision)
        
        return {
            'decision': decision,
            'confidence': overall_confidence,
            'reasoning': reasoning
        }
    
    def _generate_reasoning(self, classification_result, decision):
        """Generate human-readable reasoning for the decision"""
        item_type = classification_result['item_type']
        brand = classification_result['brand']
        type_confidence = classification_result['type_confidence']
        brand_confidence = classification_result['brand_confidence']
        overall_confidence = classification_result['overall_confidence']
        
        if decision == "Accept":
            reasoning = f"Item accepted: {item_type} item identified as {brand} brand. "
            reasoning += f"Type confidence: {type_confidence:.2f}, Brand confidence: {brand_confidence:.2f}. "
            reasoning += f"Overall confidence ({overall_confidence:.2f}) meets threshold ({self.confidence_threshold})."
        else:
            reasoning = f"Item rejected: {item_type} item identified as {brand} brand. "
            reasoning += f"Type confidence: {type_confidence:.2f}, Brand confidence: {brand_confidence:.2f}. "
            reasoning += f"Overall confidence ({overall_confidence:.2f}) below threshold ({self.confidence_threshold})."
        
        return reasoning
