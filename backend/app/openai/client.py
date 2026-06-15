import json
from typing import List, Dict, Any, Optional
from openai import OpenAI
from app.core.config import settings

class OpenAIClient:
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL

    def get_embedding(self, text: str) -> List[float]:
        """Generate vector embedding for the input text."""
        response = self.client.embeddings.create(
            model="text-embedding-3-small",
            input=[text]
        )
        return response.data[0].embedding

    def parse_search_query(self, query: str) -> Dict[str, Any]:
        """Translate natural language search queries into structured attributes."""
        system_prompt = (
            "You are a music instrument store query parser. Parse the user query and extract filters "
            "into a JSON object with exactly these fields: "
            "category (string, e.g., 'Acoustic Guitar', 'Keyboard', 'Electronic Drums', 'Violin', etc. - set to null if not specified), "
            "brand (string or null), "
            "budget (number or null - maximum price filter), "
            "genre (string or null), "
            "skill_level (string or null - e.g., 'Beginner', 'Intermediate', 'Advanced'). "
            "Return ONLY a JSON object."
        )
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Parse: {query}"}
                ],
                response_format={"type": "json_object"},
                temperature=0.0
            )
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            # Fallback in case of API errors or parsing failures
            print(f"Error in parse_search_query: {e}")
            return {"category": None, "brand": None, "budget": None, "genre": None, "skill_level": None}

    def explain_recommendation(self, product: Dict[str, Any], query_or_prefs: str) -> str:
        """Generate a short, friendly, and persuasive 1-2 sentence explanation for a product."""
        system_prompt = (
            "You are an expert music instrument advisor. Explain to the user why the recommended product fits their query/preferences. "
            "Be friendly, professional, and keep the explanation to 1-2 sentences. Do not use generic statements; mention product specific details."
        )
        user_message = (
            f"User context: {query_or_prefs}\n"
            f"Product: {product['name']} ({product['category']})\n"
            f"Brand: {product['brand']}, Price: {product['price']} INR, Rating: {product['rating']}, Skill Level: {product['skill_level']}\n"
            f"Genres: {', '.join(product['genres'])}\n"
            f"Description: {product['description']}"
        )
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.7,
                max_tokens=150
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error explaining recommendation: {e}")
            return f"Great choice for {product['skill_level']} players who love {', '.join(product['genres'])} music."

    def chat_completion(
        self,
        message: str,
        history: List[Dict[str, str]],
        catalog_summary: str
    ) -> Dict[str, Any]:
        """Conduct an assistant chat. Returns conversational response and structural recommended product IDs."""
        system_prompt = (
            "You are Antigravity, a professional and friendly musical instrument shopping assistant. "
            "You help users choose the best musical instruments (guitars, keyboards, drums, violins, woodwinds, etc.) and accessories.\n\n"
            "Here is the product catalog with IDs and brief details:\n"
            f"{catalog_summary}\n\n"
            "Instructions:\n"
            "1. Answer the user's question, provide expert recommendations, and guide them on their musical journey.\n"
            "2. Under the hood, identify which specific product IDs from the catalog are highly relevant to your response. "
            "Include up to 3 product IDs in the 'recommended_product_ids' field.\n"
            "3. Return your response ONLY as a JSON object with these two fields:\n"
            "   - 'reply': a markdown-formatted string with your response to the user. Be helpful and natural.\n"
            "   - 'recommended_product_ids': a list of integers representing matching product IDs from the catalog. "
            "If no instruments are being suggested in this turn, return an empty list [].\n\n"
            "Return ONLY JSON."
        )

        messages = [{"role": "system", "content": system_prompt}]
        for msg in history:
            messages.append({"role": msg["role"], "content": msg["content"]})
        messages.append({"role": "user", "content": message})

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                response_format={"type": "json_object"},
                temperature=0.7
            )
            data = json.loads(response.choices[0].message.content)
            # Ensure keys are present
            if "reply" not in data:
                data["reply"] = "I can help you find the perfect musical instrument. Could you tell me more about your experience and budget?"
            if "recommended_product_ids" not in data:
                data["recommended_product_ids"] = []
            return data
        except Exception as e:
            print(f"Error in chat_completion: {e}")
            return {
                "reply": "I apologize, I encountered an issue accessing my recommendation system. Please tell me what instrument you are interested in!",
                "recommended_product_ids": []
            }
