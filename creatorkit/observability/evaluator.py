"""Content evaluation pipeline"""

from typing import Dict, Any, List
from pydantic import BaseModel
from datetime import datetime

from .logger import get_logger


class EvaluationResult(BaseModel):
    """Result of content evaluation"""
    
    content_type: str
    content: str
    scores: Dict[str, float]
    overall_score: float
    feedback: List[str]
    timestamp: datetime = datetime.now()


class Evaluator:
    """Evaluates generated content quality"""
    
    def __init__(self):
        self.logger = get_logger("evaluator")
    
    def evaluate(self, content: str, content_type: str) -> EvaluationResult:
        """Evaluate content and return scores"""
        
        self.logger.info(f"Evaluating {content_type} content")
        
        scores = {}
        feedback = []
        
        # Length evaluation
        word_count = len(content.split())
        if content_type == "reel_script":
            length_score = self._score_length(word_count, min_words=50, max_words=200)
            if word_count < 50:
                feedback.append("Script is too short. Consider adding more detail.")
            elif word_count > 200:
                feedback.append("Script is too long. Consider making it more concise.")
        elif content_type == "caption":
            length_score = self._score_length(word_count, min_words=10, max_words=100)
            if word_count < 10:
                feedback.append("Caption is too short.")
        else:
            length_score = self._score_length(word_count, min_words=20, max_words=300)
        
        scores["length"] = length_score
        
        # Engagement evaluation
        engagement_score = self._evaluate_engagement(content)
        scores["engagement"] = engagement_score
        
        if engagement_score < 60:
            feedback.append("Consider adding more engaging elements (questions, calls-to-action).")
        
        # Structure evaluation
        structure_score = self._evaluate_structure(content, content_type)
        scores["structure"] = structure_score
        
        if structure_score < 60:
            feedback.append("Content structure could be improved.")
        
        # Clarity evaluation
        clarity_score = self._evaluate_clarity(content)
        scores["clarity"] = clarity_score
        
        if clarity_score < 60:
            feedback.append("Content clarity could be improved. Use simpler language.")
        
        # Calculate overall score
        overall_score = sum(scores.values()) / len(scores)
        
        if overall_score >= 80:
            feedback.append("✓ Excellent content quality!")
        elif overall_score >= 60:
            feedback.append("✓ Good content, minor improvements suggested.")
        else:
            feedback.append("⚠ Content needs improvement.")
        
        self.logger.info(f"Evaluation complete: {overall_score:.1f}/100")
        
        return EvaluationResult(
            content_type=content_type,
            content=content,
            scores=scores,
            overall_score=overall_score,
            feedback=feedback
        )
    
    def _score_length(self, word_count: int, min_words: int, max_words: int) -> float:
        """Score content length"""
        
        if word_count < min_words:
            return (word_count / min_words) * 100
        elif word_count > max_words:
            return max(0, 100 - ((word_count - max_words) / max_words) * 50)
        else:
            return 100.0
    
    def _evaluate_engagement(self, content: str) -> float:
        """Evaluate engagement potential"""
        
        score = 50.0  # Base score
        
        # Check for questions
        if "?" in content:
            score += 15
        
        # Check for exclamations
        if "!" in content:
            score += 10
        
        # Check for calls to action
        cta_keywords = ["click", "follow", "share", "comment", "like", "subscribe", "check out", "learn more"]
        if any(keyword in content.lower() for keyword in cta_keywords):
            score += 15
        
        # Check for emojis (basic check)
        if any(ord(char) > 127 for char in content):
            score += 10
        
        return min(100.0, score)
    
    def _evaluate_structure(self, content: str, content_type: str) -> float:
        """Evaluate content structure"""
        
        score = 60.0  # Base score
        
        lines = content.split('\n')
        non_empty_lines = [line for line in lines if line.strip()]
        
        # Check for paragraphs/sections
        if len(non_empty_lines) > 1:
            score += 20
        
        # Check for formatting
        if any(line.startswith('#') or line.startswith('-') or line.startswith('*') for line in lines):
            score += 20
        
        return min(100.0, score)
    
    def _evaluate_clarity(self, content: str) -> float:
        """Evaluate content clarity"""
        
        score = 70.0  # Base score
        
        words = content.split()
        if not words:
            return 0.0
        
        # Average word length (simpler words = higher clarity)
        avg_word_length = sum(len(word) for word in words) / len(words)
        
        if avg_word_length < 5:
            score += 20
        elif avg_word_length < 7:
            score += 10
        
        # Sentence count
        sentences = content.split('.')
        if len(sentences) > 1:
            score += 10
        
        return min(100.0, score)
    
    def batch_evaluate(self, contents: List[Dict[str, str]]) -> List[EvaluationResult]:
        """Evaluate multiple pieces of content"""
        
        results = []
        for item in contents:
            result = self.evaluate(item["content"], item["content_type"])
            results.append(result)
        
        return results
