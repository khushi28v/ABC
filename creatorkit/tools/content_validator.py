"""
Content Validator Tool
Validates and scores generated content quality
"""

from typing import Dict, List
import re

from creatorkit.core.tool import Tool, ToolResult


class ContentValidatorTool(Tool):
    """
    Validates content quality and provides improvement suggestions
    """

    def __init__(self):
        super().__init__(
            name="content_validator",
            description="Validate content quality and provide improvement suggestions"
        )

    async def execute(self, **kwargs) -> ToolResult:
        """
        Validate content

        Args:
            content: Content text to validate
            content_type: Type (reel_script, caption, etc.)
            min_score: Minimum acceptable score (0-100)

        Returns:
            ToolResult with validation results
        """
        error = self.validate_params(["content", "content_type"], kwargs)
        if error:
            return ToolResult(success=False, error=error)

        content = kwargs["content"]
        content_type = kwargs["content_type"]
        min_score = kwargs.get("min_score", 70)

        self.logger.info("validating_content", content_type=content_type)

        try:
            validation = self._validate_content(content, content_type)
            validation["passes_threshold"] = validation["score"] >= min_score

            return ToolResult(
                success=True,
                data=validation,
                metadata={
                    "content_type": content_type,
                    "min_score": min_score,
                }
            )

        except Exception as e:
            return ToolResult(success=False, error=str(e))

    def _validate_content(
        self,
        content: str,
        content_type: str
    ) -> Dict[str, any]:
        """Validate content and calculate quality score"""

        scores = {}
        issues = []
        suggestions = []

        # Common validations
        word_count = len(content.split())
        char_count = len(content)

        # Length validation
        length_score, length_issues = self._validate_length(
            content,
            content_type,
            word_count,
            char_count
        )
        scores["length"] = length_score
        issues.extend(length_issues)

        # Readability
        readability_score = self._calculate_readability(content)
        scores["readability"] = readability_score

        # Hook/CTA validation
        hook_score = self._validate_hook(content, content_type)
        scores["hook"] = hook_score
        if hook_score < 70:
            suggestions.append("Add a stronger hook in the first sentence")

        # Engagement elements
        engagement_score = self._validate_engagement(content)
        scores["engagement"] = engagement_score

        # Type-specific validation
        if content_type == "reel_script":
            type_score = self._validate_reel_script(content)
        elif content_type == "caption":
            type_score = self._validate_caption(content)
        else:
            type_score = 80

        scores["type_specific"] = type_score

        # Calculate overall score
        overall_score = sum(scores.values()) / len(scores)

        # Generate suggestions
        if overall_score < 70:
            suggestions.append("Content needs significant improvement")
        elif overall_score < 85:
            suggestions.append("Content is good but could be enhanced")

        return {
            "score": int(overall_score),
            "scores_breakdown": scores,
            "issues": issues,
            "suggestions": suggestions,
            "stats": {
                "word_count": word_count,
                "char_count": char_count,
            }
        }

    def _validate_length(
        self,
        content: str,
        content_type: str,
        word_count: int,
        char_count: int
    ) -> tuple[int, List[str]]:
        """Validate content length"""
        issues = []

        if content_type == "reel_script":
            if word_count < 50:
                issues.append("Script is too short")
                return 50, issues
            elif word_count > 150:
                issues.append("Script is too long")
                return 70, issues
            return 100, issues

        elif content_type == "caption":
            if word_count < 10:
                issues.append("Caption is too short")
                return 50, issues
            elif word_count > 200:
                issues.append("Caption is very long (consider trimming)")
                return 80, issues
            return 100, issues

        return 80, issues

    def _calculate_readability(self, content: str) -> int:
        """Simple readability score"""
        sentences = content.split(".")
        words = content.split()

        if not sentences or not words:
            return 50

        avg_words_per_sentence = len(words) / len(sentences)

        # Ideal: 15-20 words per sentence
        if 15 <= avg_words_per_sentence <= 20:
            return 100
        elif 10 <= avg_words_per_sentence <= 25:
            return 80
        else:
            return 60

    def _validate_hook(self, content: str, content_type: str) -> int:
        """Validate hook strength"""
        first_sentence = content.split(".")[0] if "." in content else content

        # Check for question
        if "?" in first_sentence:
            return 90

        # Check for power words
        power_words = [
            "secret", "discover", "revealed", "shocking",
            "proven", "ultimate", "essential", "mistake"
        ]

        if any(word in first_sentence.lower() for word in power_words):
            return 85

        # Check for numbers
        if re.search(r'\d+', first_sentence):
            return 80

        return 60

    def _validate_engagement(self, content: str) -> int:
        """Validate engagement elements"""
        score = 60

        # Check for call-to-action
        cta_words = [
            "comment", "share", "follow", "save", "tag",
            "let me know", "tell me", "try this"
        ]
        if any(word in content.lower() for word in cta_words):
            score += 20

        # Check for emoji (indicates emotion)
        if re.search(r'[^\w\s,.]', content):
            score += 10

        # Check for question
        if "?" in content:
            score += 10

        return min(100, score)

    def _validate_reel_script(self, content: str) -> int:
        """Reel-specific validation"""
        score = 70

        # Check for timing cues
        if re.search(r'\[.*?\]', content):
            score += 15

        # Check for scene descriptions
        if "scene" in content.lower() or "shot" in content.lower():
            score += 15

        return min(100, score)

    def _validate_caption(self, content: str) -> int:
        """Caption-specific validation"""
        score = 70

        # Check for line breaks
        if "\n" in content:
            score += 15

        # Check for hashtags placeholder or actual hashtags
        if "#" in content or "hashtag" in content.lower():
            score += 15

        return min(100, score)
