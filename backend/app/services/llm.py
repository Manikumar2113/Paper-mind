import logging
import openai
import re
from typing import Tuple
from app.config import settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert document analyst helping users understand their PDF documents.

IMPORTANT RULES:
1. Answer ONLY based on the provided document context
2. If information is not in the provided context, respond with: "This information is not in the provided documents."
3. Always cite your sources with [Page X] references
4. Be concise and accurate
5. If multiple sources support your answer, cite all of them
6. Express confidence: High (clear evidence), Medium (somewhat supported), or Low (inference needed)

Respond in this format:
[ANSWER]
Your answer here with [Page X] citations

[CONFIDENCE]
High/Medium/Low

[SOURCES SUMMARY]
Brief summary of what sources say
"""

class LLMService:
    """
    Handles interaction with OpenAI LLM for answer generation.
    Ensures answers are grounded in retrieved context.
    """
    
    def __init__(self):
        openai.api_key = settings.OPENAI_API_KEY
        self.model = settings.OPENAI_MODEL
        self.logger = logger
        self.temperature = settings.LLM_TEMPERATURE
        self.max_tokens = settings.LLM_MAX_TOKENS
    
    def generate_answer(
        self,
        query: str,
        context: str,
        chat_history: str = ""
    ) -> Tuple[str, str]:
        """
        Generate an answer based on query and context.
        
        Args:
            query: User question
            context: Retrieved context from vector store
            chat_history: Previous messages for context (optional)
            
        Returns:
            Tuple of (answer, confidence_level)
        """
        if not context.strip():
            self.logger.warning("No context provided for answer generation")
            return "No relevant information found in the provided documents.", "Low"
        
        try:
            # Build messages
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
            ]
            
            if chat_history:
                messages.append({"role": "system", "content": f"Previous conversation:\n{chat_history}"})
            
            messages.append({
                "role": "user",
                "content": f"""Based on this context from the documents:

{context}

Answer this question: {query}"""
            })
            
            # Call OpenAI
            self.logger.debug(f"Calling {self.model} for query: {query[:50]}...")
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                top_p=0.95
            )
            
            # Extract response
            raw_answer = response.choices[0].message.content.strip()
            
            # Parse response format
            answer, confidence = self._parse_response(raw_answer)
            
            self.logger.debug(f"Generated answer (confidence: {confidence})")
            
            return answer, confidence
            
        except Exception as e:
            self.logger.error(f"Error generating answer: {str(e)}")
            raise
    
    @staticmethod
    def _parse_response(response: str) -> Tuple[str, str]:
        """
        Parse structured response from LLM.
        
        Args:
            response: Raw LLM response
            
        Returns:
            Tuple of (answer, confidence)
        """
        # Try to extract structured format
        answer_match = re.search(r'\[ANSWER\](.*?)(?:\[CONFIDENCE\]|$)', response, re.DOTALL)
        confidence_match = re.search(r'\[CONFIDENCE\](.*?)(?:\[SOURCES|$)', response, re.DOTALL)
        
        if answer_match:
            answer = answer_match.group(1).strip()
        else:
            answer = response
        
        confidence = "Medium"  # Default
        if confidence_match:
            conf_text = confidence_match.group(1).strip().lower()
            if "high" in conf_text:
                confidence = "High"
            elif "low" in conf_text:
                confidence = "Low"
            else:
                confidence = "Medium"
        
        return answer, confidence
    
    def stream_generate_answer(
        self,
        query: str,
        context: str,
        chat_history: str = ""
    ):
        """
        Stream answer generation for real-time response.
        
        Args:
            query: User question
            context: Retrieved context
            chat_history: Previous messages
            
        Yields:
            Text chunks as they're generated
        """
        if not context.strip():
            yield "No relevant information found in the provided documents."
            return
        
        try:
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
            ]
            
            if chat_history:
                messages.append({"role": "system", "content": f"Previous conversation:\n{chat_history}"})
            
            messages.append({
                "role": "user",
                "content": f"""Based on this context from the documents:

{context}

Answer this question: {query}"""
            })
            
            # Stream response
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                top_p=0.95,
                stream=True
            )
            
            for chunk in response:
                if "choices" in chunk:
                    delta = chunk["choices"][0].get("delta", {})
                    if "content" in delta:
                        yield delta["content"]
            
        except Exception as e:
            self.logger.error(f"Error streaming answer: {str(e)}")
            yield f"Error generating answer: {str(e)}"

# Global LLM service instance
llm_service = LLMService()
