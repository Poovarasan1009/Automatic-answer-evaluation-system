"""
TOP 1% AI MODEL - Advanced Answer Evaluator
This is what makes your project special
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import Dict, List, Tuple
import re
from collections import Counter
import json

class AdvancedAnswerEvaluator:
    """
    NOVEL 4-Layer Evaluation System:
    1. Conceptual Understanding (What concepts are discussed?)
    2. Semantic Similarity (What meaning is conveyed?)
    3. Structural Coherence (How well is it organized?)
    4. Completeness Assessment (How complete is the answer?)
    """
    
    def __init__(self, use_gpu: bool = False):
        self.device = torch.device("cuda" if use_gpu and torch.cuda.is_available() else "cpu")
        print(f"🚀 Using device: {self.device}")
        
        # Load AI models
        self.load_models()
        
        # Academic vocabulary
        self.academic_terms = {
            'hypothesis', 'theory', 'experiment', 'analysis', 'conclusion',
            'methodology', 'results', 'discussion', 'variable', 'constant',
            'control', 'dependent', 'independent', 'quantitative', 'qualitative',
            'photosynthesis', 'mitosis', 'algorithm', 'database', 'neural',
            'network', 'optimization', 'complexity', 'efficiency', 'sustainable',
            'renewable', 'environmental', 'economic', 'social', 'political'
        }
        
        # Connector words for structure analysis
        self.connectors = [
            'however', 'therefore', 'because', 'thus', 'consequently',
            'furthermore', 'moreover', 'in addition', 'firstly', 'secondly',
            'finally', 'in conclusion', 'for example', 'specifically',
            'on the other hand', 'similarly', 'conversely', 'additionally'
        ]
        
        # Question type classifiers
        self.question_patterns = {
            'definition': ['define', 'what is', 'meaning of', 'explain the term'],
            'explanation': ['explain', 'describe', 'discuss', 'elaborate'],
            'comparison': ['compare', 'contrast', 'difference between', 'similarities'],
            'advantages': ['advantages', 'benefits', 'pros', 'strengths'],
            'disadvantages': ['disadvantages', 'drawbacks', 'cons', 'limitations'],
            'process': ['how', 'process', 'steps', 'procedure', 'mechanism']
        }
    
    def load_models(self):
        """Load AI models for evaluation"""
        print("📥 Loading AI models...")
        
        try:
            # Load sentence transformer for semantic similarity
            from sentence_transformers import SentenceTransformer
            self.semantic_model = SentenceTransformer('all-MiniLM-L6-v2').to(self.device)
            print("✓ Semantic model loaded")
        except:
            print("⚠ Semantic model not available, using fallback")
            self.semantic_model = None
        
        try:
            # Load transformers for contextual understanding
            from transformers import AutoTokenizer, AutoModel
            self.tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")
            self.transformer_model = AutoModel.from_pretrained("bert-base-uncased").to(self.device)
            print("✓ Contextual model loaded")
        except:
            print("⚠ Transformer model not available")
            self.transformer_model = None
    
    def evaluate(self, question: str, ideal_answer: str, student_answer: str) -> Dict:
        """
        Main evaluation function
        Returns comprehensive evaluation results
        """
        # Clean inputs
        question_clean = self.preprocess_text(question)
        ideal_clean = self.preprocess_text(ideal_answer)
        student_clean = self.preprocess_text(student_answer)
        
        print(f"\n🔍 Evaluating answer...")
        print(f"   Question: {question[:50]}...")
        print(f"   Student Answer: {student_answer[:50]}...")
        
        # Layer 1: Conceptual Understanding
        print("   📚 Layer 1: Analyzing concepts...")
        concept_score, concept_details = self.evaluate_concepts(question_clean, ideal_clean, student_clean)
        
        # Layer 2: Semantic Similarity
        print("   💭 Layer 2: Checking meaning...")
        semantic_score, semantic_details = self.evaluate_semantics(ideal_clean, student_clean)
        
        # Layer 3: Structural Coherence
        print("   🏗️  Layer 3: Evaluating structure...")
        structure_score, structure_details = self.evaluate_structure(student_clean)
        
        # Layer 4: Completeness Assessment
        print("   ✅ Layer 4: Assessing completeness...")
        completeness_score, completeness_details = self.evaluate_completeness(question_clean, student_clean, ideal_clean)
        
        # Calculate dynamic weights based on question type
        question_type = self.classify_question(question)
        weights = self.get_dynamic_weights(question_type, [
            concept_score, semantic_score, structure_score, completeness_score
        ])
        
        # Calculate final score
        final_score = (
            weights[0] * concept_score +
            weights[1] * semantic_score +
            weights[2] * structure_score +
            weights[3] * completeness_score
        ) * 100
        
        # Generate detailed feedback
        feedback = self.generate_feedback(
            concept_score, semantic_score, structure_score, completeness_score,
            concept_details, completeness_details
        )
        
        # Calculate confidence
        confidence = self.calculate_confidence([
            concept_score, semantic_score, structure_score, completeness_score
        ])
        
        # Prepare results
        results = {
            "final_score": round(final_score, 2),
            "confidence": confidence,
            "layer_scores": {
                "conceptual": round(concept_score * 100, 2),
                "semantic": round(semantic_score * 100, 2),
                "structural": round(structure_score * 100, 2),
                "completeness": round(completeness_score * 100, 2)
            },
            "weights": [round(w, 3) for w in weights],
            "question_type": question_type,
            "feedback": feedback,
            "details": {
                "conceptual": concept_details,
                "semantic": semantic_details,
                "structural": structure_details,
                "completeness": completeness_details
            }
        }
        
        print(f"   🎯 Final Score: {results['final_score']}/100")
        print(f"   📊 Confidence: {results['confidence']}%")
        
        return results
    
    def preprocess_text(self, text: str) -> str:
        """Clean and preprocess text"""
        text = text.lower()
        text = re.sub(r'[^\w\s]', ' ', text)  # Remove punctuation
        text = re.sub(r'\s+', ' ', text)      # Remove extra spaces
        return text.strip()
    
    def evaluate_concepts(self, question: str, ideal: str, student: str) -> Tuple[float, Dict]:
        """Layer 1: Evaluate conceptual understanding"""
        # Extract key concepts
        question_concepts = self.extract_concepts(question)
        ideal_concepts = self.extract_concepts(ideal)
        student_concepts = self.extract_concepts(student)
        
        # Required concepts = question concepts + ideal answer concepts
        required_concepts = set(question_concepts + ideal_concepts)
        student_concepts_set = set(student_concepts)
        
        # Calculate coverage
        if not required_concepts:
            return 0.5, {"message": "No key concepts identified"}
        
        matched_concepts = required_concepts.intersection(student_concepts_set)
        coverage = len(matched_concepts) / len(required_concepts)
        
        # Weight concepts by importance
        concept_importance = self.calculate_concept_importance(ideal, list(required_concepts))
        weighted_score = 0
        
        for concept in required_concepts:
            importance = concept_importance.get(concept, 1.0)
            if concept in matched_concepts:
                weighted_score += importance
        
        if sum(concept_importance.values()) > 0:
            final_score = weighted_score / sum(concept_importance.values())
        else:
            final_score = coverage
        
        details = {
            "required_concepts": list(required_concepts),
            "student_concepts": list(student_concepts_set),
            "matched_concepts": list(matched_concepts),
            "coverage_percentage": round(coverage * 100, 1),
            "concept_count": len(required_concepts),
            "matched_count": len(matched_concepts)
        }
        
        return min(final_score, 1.0), details
    
    def evaluate_semantics(self, ideal: str, student: str) -> Tuple[float, Dict]:
        """Layer 2: Evaluate semantic similarity"""
        if self.semantic_model is not None:
            # Use sentence transformer for accurate semantic similarity
            try:
                ideal_embedding = self.semantic_model.encode(ideal, convert_to_tensor=True)
                student_embedding = self.semantic_model.encode(student, convert_to_tensor=True)
                
                similarity = F.cosine_similarity(ideal_embedding, student_embedding, dim=0).item()
                # Convert from [-1, 1] to [0, 1]
                normalized_score = (similarity + 1) / 2
                
                details = {
                    "method": "sentence_transformer",
                    "cosine_similarity": similarity,
                    "model": "all-MiniLM-L6-v2"
                }
                
                return normalized_score, details
            except:
                pass
        
        # Fallback: Jaccard similarity
        ideal_words = set(ideal.split())
        student_words = set(student.split())
        
        if not ideal_words or not student_words:
            return 0.0, {"method": "jaccard_fallback", "error": "Empty text"}
        
        intersection = ideal_words.intersection(student_words)
        union = ideal_words.union(student_words)
        
        jaccard = len(intersection) / len(union)
        
        details = {
            "method": "jaccard_fallback",
            "jaccard_similarity": jaccard,
            "common_words": len(intersection),
            "total_unique_words": len(union)
        }
        
        return jaccard, details
    
    def evaluate_structure(self, answer: str) -> Tuple[float, Dict]:
        """Layer 3: Evaluate structural coherence"""
        # Count sentences
        sentences = re.split(r'[.!?]+', answer)
        sentences = [s.strip() for s in sentences if s.strip()]
        sentence_count = len(sentences)
        
        # Sentence length score
        if 2 <= sentence_count <= 8:
            length_score = 1.0
        elif sentence_count == 1:
            length_score = 0.6
        elif sentence_count == 0:
            length_score = 0.0
        else:
            length_score = 8 / sentence_count
        
        # Connector words score
        connector_count = sum(1 for connector in self.connectors if connector in answer.lower())
        connector_score = min(connector_count / 3, 1.0)
        
        # Word count analysis
        words = answer.split()
        word_count = len(words)
        
        if 15 <= word_count <= 100:
            word_score = 1.0
        elif word_count < 15:
            word_score = word_count / 15
        else:
            word_score = 100 / word_count
        
        # Paragraph structure (simplified)
        paragraph_count = answer.count('\n\n') + 1
        if 1 <= paragraph_count <= 3:
            paragraph_score = 1.0
        else:
            paragraph_score = 0.7
        
        # Calculate overall structure score
        structure_score = (
            0.25 * length_score +
            0.25 * connector_score +
            0.25 * word_score +
            0.25 * paragraph_score
        )
        
        details = {
            "sentence_count": sentence_count,
            "word_count": word_count,
            "connector_count": connector_count,
            "paragraph_count": paragraph_count,
            "length_score": length_score,
            "connector_score": connector_score,
            "word_score": word_score,
            "paragraph_score": paragraph_score
        }
        
        return structure_score, details
    
    def evaluate_completeness(self, question: str, student: str, ideal: str) -> Tuple[float, Dict]:
        """Layer 4: Evaluate answer completeness"""
        # Extract key phrases from question
        question_keywords = self.extract_keywords(question)
        
        if not question_keywords:
            return 0.5, {"message": "No keywords found in question"}
        
        # Check keyword coverage
        student_lower = student.lower()
        covered_keywords = []
        missing_keywords = []
        
        for keyword in question_keywords:
            if keyword in student_lower:
                covered_keywords.append(keyword)
            else:
                missing_keywords.append(keyword)
        
        coverage = len(covered_keywords) / len(question_keywords)
        
        # Check if answer addresses the main question
        question_type = self.classify_question(question)
        type_score = self.evaluate_question_type_coverage(question_type, student, ideal)
        
        # Calculate overall completeness
        completeness_score = 0.7 * coverage + 0.3 * type_score
        
        details = {
            "question_keywords": question_keywords,
            "covered_keywords": covered_keywords,
            "missing_keywords": missing_keywords,
            "coverage_percentage": round(coverage * 100, 1),
            "question_type": question_type,
            "type_score": type_score
        }
        
        return completeness_score, details
    
    def extract_concepts(self, text: str, top_n: int = 10) -> List[str]:
        """Extract key concepts from text"""
        words = text.split()
        
        # Filter out common words and short words
        common_words = {'the', 'and', 'is', 'in', 'to', 'of', 'for', 'with', 'on', 'that', 'this', 'are', 'as', 'be'}
        filtered = [w for w in words if w not in common_words and len(w) > 2]
        
        # Count frequency
        word_counts = Counter(filtered)
        
        # Get most frequent words
        concepts = [word for word, count in word_counts.most_common(top_n)]
        
        # Add academic terms if present
        for term in self.academic_terms:
            if term in text and term not in concepts:
                concepts.append(term)
        
        return concepts
    
    def extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from question"""
        # Remove question words
        question_words = {'what', 'who', 'where', 'when', 'why', 'how', 'explain', 'describe', 'discuss'}
        words = text.split()
        keywords = [w for w in words if w not in question_words and len(w) > 2]
        
        return keywords[:5]  # Return top 5 keywords
    
    def calculate_concept_importance(self, text: str, concepts: List[str]) -> Dict[str, float]:
        """Calculate importance of each concept using TF-IDF like approach"""
        words = text.split()
        total_words = len(words)
        
        if total_words == 0:
            return {concept: 1.0 for concept in concepts}
        
        importance = {}
        for concept in concepts:
            # Term frequency
            freq = words.count(concept)
            tf = freq / total_words
            
            # Simple importance score
            importance[concept] = tf + 0.1  # Add smoothing
        
        return importance
    
    def classify_question(self, question: str) -> str:
        """Classify question type"""
        question_lower = question.lower()
        
        for q_type, patterns in self.question_patterns.items():
            for pattern in patterns:
                if pattern in question_lower:
                    return q_type
        
        return 'general'
    
    def evaluate_question_type_coverage(self, q_type: str, student_answer: str, ideal_answer: str) -> float:
        """Evaluate if answer properly addresses question type"""
        student_lower = student_answer.lower()
        
        if q_type == 'definition':
            # Definitions should be concise and precise
            if 'is defined as' in student_lower or 'means' in student_lower:
                return 1.0
            elif len(student_answer.split()) < 30:
                return 0.8
            else:
                return 0.6
        
        elif q_type == 'explanation':
            # Explanations should have examples
            example_words = ['for example', 'for instance', 'such as', 'like', 'example']
            if any(word in student_lower for word in example_words):
                return 1.0
            elif len(student_answer.split()) > 40:
                return 0.8
            else:
                return 0.6
        
        elif q_type == 'comparison':
            # Comparisons should have contrast words
            contrast_words = ['however', 'but', 'although', 'while', 'whereas', 'on the other hand']
            if any(word in student_lower for word in contrast_words):
                return 1.0
            else:
                return 0.6
        
        elif q_type in ['advantages', 'disadvantages']:
            # Should list multiple points
            points = student_lower.count('•') + student_lower.count('-') + student_lower.count('firstly')
            if points >= 2:
                return 1.0
            elif points == 1:
                return 0.7
            else:
                return 0.5
        
        elif q_type == 'process':
            # Should have sequence words
            sequence_words = ['first', 'then', 'next', 'after', 'finally', 'step']
            sequence_count = sum(1 for word in sequence_words if word in student_lower)
            if sequence_count >= 2:
                return 1.0
            elif sequence_count == 1:
                return 0.7
            else:
                return 0.5
        
        else:
            return 0.7
    
    def get_dynamic_weights(self, question_type: str, scores: List[float]) -> List[float]:
        """Get dynamic weights based on question type and scores"""
        # Base weights for each question type
        weight_templates = {
            'definition': [0.4, 0.3, 0.1, 0.2],      # Emphasize concepts
            'explanation': [0.3, 0.4, 0.2, 0.1],     # Emphasize semantics
            'comparison': [0.2, 0.3, 0.4, 0.1],      # Emphasize structure
            'advantages': [0.3, 0.3, 0.3, 0.1],
            'disadvantages': [0.3, 0.3, 0.3, 0.1],
            'process': [0.2, 0.3, 0.4, 0.1],
            'general': [0.25, 0.35, 0.2, 0.2]
        }
        
        base_weights = weight_templates.get(question_type, [0.25, 0.25, 0.25, 0.25])
        
        # Adjust weights based on confidence in each layer
        adjusted_weights = []
        for i, (base_weight, score) in enumerate(zip(base_weights, scores)):
            # Increase weight for layers where we have high confidence
            adjustment = score * 0.2
            adjusted = base_weight + adjustment
            adjusted_weights.append(adjusted)
        
        # Normalize to sum to 1
        total = sum(adjusted_weights)
        if total > 0:
            normalized = [w / total for w in adjusted_weights]
        else:
            normalized = base_weights
        
        return normalized
    
    def generate_feedback(self, concept_score, semantic_score, structure_score,
                         completeness_score, concept_details, completeness_details) -> str:
        """Generate constructive feedback for students"""
        feedback_parts = []
        
        # Concept feedback
        if concept_score < 0.6:
            missing = concept_details.get("required_concepts", [])
            matched = concept_details.get("matched_concepts", [])
            if len(missing) > len(matched):
                feedback_parts.append(f"Focus on key concepts like '{missing[0] if missing else 'main topic'}'")
        
        # Semantic feedback
        if semantic_score < 0.5:
            feedback_parts.append("Try to express ideas more clearly using proper terminology")
        
        # Structure feedback
        if structure_score < 0.6:
            feedback_parts.append("Improve answer structure with connecting words and clear paragraphs")
        
        # Completeness feedback
        if completeness_score < 0.7:
            missing = completeness_details.get("missing_keywords", [])
            if missing:
                feedback_parts.append(f"Address points related to '{missing[0]}'")
        
        # Positive feedback
        if concept_score > 0.8 and semantic_score > 0.7:
            feedback_parts.append("Good understanding of core concepts")
        
        if structure_score > 0.8:
            feedback_parts.append("Well-structured answer")
        
        if not feedback_parts:
            feedback_parts.append("Good answer overall. Keep it up!")
        
        return " | ".join(feedback_parts)
    
    def calculate_confidence(self, scores: List[float]) -> float:
        """Calculate confidence in evaluation"""
        # Higher confidence if scores are consistent
        avg_score = np.mean(scores)
        variance = np.var(scores)
        
        if variance < 0.02:
            consistency = 0.9
        elif variance < 0.05:
            consistency = 0.7
        elif variance < 0.1:
            consistency = 0.5
        else:
            consistency = 0.3
        
        # Overall confidence
        confidence = (avg_score + consistency) / 2
        
        return round(confidence * 100, 2)


# Test function
def test_evaluator():
    """Test the advanced evaluator"""
    print("\n" + "="*60)
    print("TESTING ADVANCED ANSWER EVALUATOR")
    print("="*60)
    
    evaluator = AdvancedAnswerEvaluator()
    
    # Test case
    question = "What are the advantages of renewable energy?"
    ideal = "Renewable energy sources like solar and wind power offer several advantages including reduced greenhouse gas emissions, sustainability, lower long-term costs, energy independence, and job creation in the green energy sector."
    student = "Renewable energy is good for environment and doesn't run out. It creates jobs too."
    
    print(f"\nQuestion: {question}")
    print(f"Ideal Answer: {ideal}")
    print(f"Student Answer: {student}")
    
    result = evaluator.evaluate(question, ideal, student)
    
    print("\n" + "="*60)
    print("RESULTS:")
    print("="*60)
    print(f"Final Score: {result['final_score']}/100")
    print(f"Confidence: {result['confidence']}%")
    print(f"\nLayer Scores:")
    for layer, score in result['layer_scores'].items():
        print(f"  {layer.title()}: {score}/100")
    print(f"\nWeights: {result['weights']}")
    print(f"\nFeedback: {result['feedback']}")
    print("="*60)


if __name__ == "__main__":
    test_evaluator()