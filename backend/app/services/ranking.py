from typing import Dict, Any, List
from app.models.product import Product

class RankingService:
    def calculate_popularity_score(self, product: Product) -> float:
        """Popularity score normalized between 0.0 and 1.0 based on rating."""
        return product.rating / 5.0

    def calculate_graph_relevance(self, product: Product, intent: Dict[str, Any]) -> float:
        """
        Calculate graph relevance score based on relationships matching user intent.
        Max score is 1.0.
        """
        relevance = 0.0
        
        # 1. Genre match (Graph Edge Connection)
        target_genre = intent.get("genre")
        if target_genre:
            # Check for substring or exact match in product genres
            if any(target_genre.lower() in g.lower() or g.lower() in target_genre.lower() for g in product.genres):
                relevance += 0.4
        
        # 2. Skill Level match
        target_skill = intent.get("skill_level")
        if target_skill:
            p_skill = product.skill_level.lower()
            t_skill = target_skill.lower()
            if p_skill == t_skill:
                relevance += 0.3
            elif p_skill == "all":
                relevance += 0.2
                
        # 3. Category match
        target_category = intent.get("category")
        if target_category:
            p_cat = product.category.lower()
            t_cat = target_category.lower()
            if t_cat in p_cat or p_cat in t_cat:
                relevance += 0.2

        # 4. Brand match
        target_brand = intent.get("brand")
        if target_brand:
            if product.brand.lower() == target_brand.lower():
                relevance += 0.1

        return min(relevance, 1.0)

    def score_product(
        self,
        product: Product,
        semantic_similarity: float,
        intent: Dict[str, Any]
    ) -> float:
        """
        Rank score formula:
        score = 0.50 * semantic_similarity + 0.30 * graph_relevance + 0.20 * popularity_score
        """
        graph_relevance = self.calculate_graph_relevance(product, intent)
        popularity = self.calculate_popularity_score(product)
        
        # Guard semantic similarity bounds [0, 1]
        sim = max(0.0, min(1.0, semantic_similarity))
        
        final_score = (0.50 * sim) + (0.30 * graph_relevance) + (0.20 * popularity)
        return round(final_score, 2)
