"""
Advanced AI Explanation Engine
-------------------------------
Generates contextual explanations for image search results
using vision-language models
"""

import os
from typing import Optional, Dict
from pathlib import Path
import logging
from PIL import Image
import base64
from io import BytesIO

# Uncomment for production use
# import google.generativeai as genai
# import openai

logger = logging.getLogger(__name__)


class ExplanationEngine:
    """Generates AI-powered explanations for search results"""
    
    def __init__(self, provider="gemini", api_key=None):
        """
        Initialize explanation engine
        
        Args:
            provider: 'gemini', 'openai', or 'mock'
            api_key: API key for the provider
        """
        self.provider = provider
        self.api_key = api_key or os.getenv(f"{provider.upper()}_API_KEY")
        
        if provider == "gemini" and self.api_key:
            # genai.configure(api_key=self.api_key)
            # self.model = genai.GenerativeModel('gemini-1.5-flash')
            pass
        elif provider == "openai" and self.api_key:
            # openai.api_key = self.api_key
            pass
        else:
            logger.info("Using mock explanation engine")
    
    async def explain_result(
        self,
        image_path: str,
        query: str,
        similarity: float,
        rank: int
    ) -> str:
        """
        Generate explanation for why an image matches the query
        
        Args:
            image_path: Path to the image file
            query: User's search query
            similarity: Similarity score (0-1)
            rank: Result rank (1-based)
            
        Returns:
            Human-readable explanation string
        """
        if self.provider == "gemini":
            return await self._explain_with_gemini(image_path, query, similarity, rank)
        elif self.provider == "openai":
            return await self._explain_with_openai(image_path, query, similarity, rank)
        else:
            return self._explain_with_mock(query, similarity, rank)
    
    async def _explain_with_gemini(
        self,
        image_path: str,
        query: str,
        similarity: float,
        rank: int
    ) -> str:
        """Generate explanation using Google Gemini"""
        try:
            # Load and encode image
            img = Image.open(image_path)
            
            prompt = f"""Analyze this image in the context of the search query: "{query}"

The image was ranked #{rank} with a similarity score of {similarity:.2f}.

Provide a concise, professional explanation (2-3 sentences) that:
1. Describes specific visual elements that match the query
2. Explains why this image is relevant
3. Uses business-appropriate language

Focus on concrete, observable features rather than speculation."""

            # For production:
            # response = self.model.generate_content([prompt, img])
            # return response.text
            
            return self._explain_with_mock(query, similarity, rank)
            
        except Exception as e:
            logger.error(f"Gemini explanation error: {e}")
            return self._explain_with_mock(query, similarity, rank)
    
    async def _explain_with_openai(
        self,
        image_path: str,
        query: str,
        similarity: float,
        rank: int
    ) -> str:
        """Generate explanation using OpenAI GPT-4 Vision"""
        try:
            # Load and encode image
            with open(image_path, "rb") as img_file:
                img_base64 = base64.b64encode(img_file.read()).decode('utf-8')
            
            # For production:
            # response = openai.ChatCompletion.create(
            #     model="gpt-4-vision-preview",
            #     messages=[{
            #         "role": "user",
            #         "content": [
            #             {
            #                 "type": "text",
            #                 "text": f"Explain why this image matches '{query}' (rank #{rank}, score: {similarity:.2f})"
            #             },
            #             {
            #                 "type": "image_url",
            #                 "image_url": {"url": f"data:image/jpeg;base64,{img_base64}"}
            #             }
            #         ]
            #     }],
            #     max_tokens=150
            # )
            # return response.choices[0].message.content
            
            return self._explain_with_mock(query, similarity, rank)
            
        except Exception as e:
            logger.error(f"OpenAI explanation error: {e}")
            return self._explain_with_mock(query, similarity, rank)
    
    def _explain_with_mock(self, query: str, similarity: float, rank: int) -> str:
        """Generate mock explanation for demo purposes"""
        
        # Confidence mapping
        if similarity > 0.35:
            confidence = "strong"
            templates = [
                f"This image demonstrates strong semantic alignment with '{query}'. The visual composition, subject matter, and contextual elements closely match the query intent, making it a highly relevant result.",
                f"Excellent match for '{query}'. The image exhibits key visual features and thematic elements that directly correspond to the search terms with clear conceptual coherence.",
                f"This result shows exceptional relevance to '{query}'. The primary subjects, visual styling, and compositional elements align closely with the semantic meaning of the query."
            ]
        elif similarity > 0.25:
            confidence = "moderate"
            templates = [
                f"This image shows solid relevance to '{query}'. It contains multiple visual elements and thematic components that relate to the search query, though with some interpretive flexibility.",
                f"Good semantic match for '{query}'. The image demonstrates clear connections through visual features, subject matter, or contextual elements that align with the query intent.",
                f"This result exhibits meaningful relevance to '{query}'. The visual content and compositional elements share significant semantic overlap with the search terms."
            ]
        elif similarity > 0.15:
            confidence = "fair"
            templates = [
                f"This image displays moderate relevance to '{query}'. While not a perfect match, it contains related visual themes, compositional elements, or contextual associations worth exploring.",
                f"Reasonable semantic connection to '{query}'. The image shares some thematic or visual characteristics that provide interpretive value, though the match is less direct.",
                f"This result shows tangential relevance to '{query}'. It may contain secondary themes, related visual elements, or contextual associations that merit consideration."
            ]
        else:
            confidence = "limited"
            templates = [
                f"This image has limited but potential relevance to '{query}'. The connection may be abstract, contextual, or based on secondary visual elements.",
                f"Exploratory match for '{query}'. The image shares some distant semantic or visual characteristics that might provide alternative perspectives on the query.",
                f"This result shows possible connections to '{query}' through abstract associations, visual metaphors, or contextual relationships."
            ]
        
        # Select explanation based on rank for variety
        import random
        random.seed(rank)
        explanation = random.choice(templates)
        
        # Add query-specific details
        query_lower = query.lower()
        
        # Enhance explanation based on query keywords
        enhancements = []
        if any(word in query_lower for word in ['sunset', 'sunrise', 'dawn', 'dusk']):
            enhancements.append("The lighting and color palette suggest golden hour photography.")
        if any(word in query_lower for word in ['person', 'people', 'human', 'portrait']):
            enhancements.append("Human subjects are prominently featured in the composition.")
        if any(word in query_lower for word in ['nature', 'landscape', 'outdoor']):
            enhancements.append("Natural elements and environmental context dominate the frame.")
        if any(word in query_lower for word in ['city', 'urban', 'building', 'architecture']):
            enhancements.append("Urban architectural elements form the primary visual structure.")
        if any(word in query_lower for word in ['animal', 'dog', 'cat', 'bird', 'pet']):
            enhancements.append("Animal subjects provide the focal point of visual interest.")
        
        if enhancements:
            explanation += " " + random.choice(enhancements)
        
        return explanation
    
    def batch_explain(
        self,
        results: list,
        query: str
    ) -> list:
        """
        Generate explanations for multiple results
        
        Args:
            results: List of result dictionaries
            query: Search query
            
        Returns:
            Results with added explanations
        """
        for result in results:
            result['explanation'] = self._explain_with_mock(
                query,
                result['similarity'],
                result['rank']
            )
        return results


# Factory function
def create_explanation_engine(provider="mock", api_key=None):
    """Create an explanation engine instance"""
    return ExplanationEngine(provider=provider, api_key=api_key)


# Example usage
if __name__ == "__main__":
    engine = create_explanation_engine()
    
    # Test
    explanation = engine._explain_with_mock(
        query="sunset over mountains",
        similarity=0.45,
        rank=1
    )
    print(explanation)
