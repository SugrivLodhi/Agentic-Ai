from typing import List
from neo4j import GraphDatabase
from app.core.config import settings
from app.models.product import Product
from app.graph.service import GraphService

class Neo4jGraphService(GraphService):
    def __init__(self):
        self.driver = GraphDatabase.driver(
            settings.NEO4J_URI,
            auth=(settings.NEO4J_USERNAME, settings.NEO4J_PASSWORD)
        )

    def close(self):
        self.driver.close()

    def seed_database(self, products: List[Product]) -> None:
        """Seed Product nodes, Genre nodes, and relationship edges into Neo4j if empty."""
        with self.driver.session() as session:
            # Check if database is already seeded
            result = session.run("MATCH (p:Product) RETURN count(p) AS cnt")
            count = result.single()["cnt"]
            if count > 0:
                print("Neo4j database is already seeded with product nodes.")
                return

            print("Seeding Neo4j database with 52 product nodes and relationship edges...")
            
            # 1. Create Product nodes
            product_data = [p.model_dump() for p in products]
            session.run(
                """
                UNWIND $products AS row
                MERGE (p:Product {id: row.id})
                SET p.name = row.name,
                    p.category = row.category,
                    p.brand = row.brand,
                    p.price = row.price,
                    p.rating = row.rating,
                    p.skill_level = row.skill_level,
                    p.description = row.description
                """,
                products=product_data
            )

            # 2. Create Genre nodes and BELONGS_TO relationships
            genre_relations = []
            for p in products:
                for g in p.genres:
                    genre_relations.append({"pid": p.id, "genre": g})
            
            session.run(
                """
                UNWIND $relations AS row
                MERGE (g:Genre {name: row.genre})
                WITH g, row
                MATCH (p:Product {id: row.pid})
                MERGE (p)-[:BELONGS_TO]->(g)
                """,
                relations=genre_relations
            )

            # 3. Create SIMILAR_TO relationships (same category, price within 40%)
            session.run(
                """
                MATCH (p1:Product), (p2:Product)
                WHERE p1.category = p2.category 
                  AND p1.id < p2.id 
                  AND abs(p1.price - p2.price) <= p1.price * 0.40
                MERGE (p1)-[:SIMILAR_TO]-(p2)
                """
            )

            # 4. Create RECOMMENDED_ACCESSORY relationships
            # We map instrument types to accessory categories
            accessories_relations = []
            all_products = products
            for p in products:
                category_lower = p.category.lower()
                target_categories = []
                
                if "guitar" in category_lower:
                    target_categories = ["Guitar Accessory", "Guitar Pedal", "Amplifier"]
                elif "keyboard" in category_lower or "piano" in category_lower or "synthesizer" in category_lower:
                    target_categories = ["Keyboard Accessory", "Headphones"]
                elif "drum" in category_lower:
                    target_categories = ["Drum Accessory", "Headphones"]
                elif "violin" in category_lower:
                    target_categories = ["Violin Accessory"]
                elif "saxophone" in category_lower:
                    target_categories = ["Saxophone Accessory", "Microphone"]
                elif "flute" in category_lower:
                    target_categories = ["Microphone"]

                if target_categories:
                    matching_accs = [
                        acc for acc in all_products 
                        if acc.category in target_categories
                    ]
                    for acc in matching_accs:
                        accessories_relations.append({"pid": p.id, "acc_id": acc.id})

            session.run(
                """
                UNWIND $relations AS row
                MATCH (p:Product {id: row.pid})
                MATCH (acc:Product {id: row.acc_id})
                MERGE (p)-[:RECOMMENDED_ACCESSORY]->(acc)
                """,
                relations=accessories_relations
            )
            print("Neo4j database seeding successfully completed.")

    def _record_to_product(self, record) -> Product:
        node = record["n"]
        return Product(
            id=node["id"],
            name=node["name"],
            category=node["category"],
            brand=node["brand"],
            price=node["price"],
            skill_level=node["skill_level"],
            description=node["description"],
            rating=node["rating"],
            genres=[]  # Mapped via Cypher relation query if needed, or default empty
        )

    def get_related_products(self, product_id: int) -> List[Product]:
        query = (
            "MATCH (p:Product {id: $pid})-[:SIMILAR_TO]-(n:Product) "
            "RETURN n ORDER BY abs(n.price - p.price) ASC LIMIT 4"
        )
        with self.driver.session() as session:
            result = session.run(query, pid=product_id)
            products = []
            for record in result:
                p = self._record_to_product(record)
                # Populate genres from list of genres linked to it
                genre_res = session.run("MATCH (p:Product {id: $pid})-[:BELONGS_TO]->(g:Genre) RETURN g.name AS name", pid=p.id)
                p.genres = [r["name"] for r in genre_res]
                products.append(p)
            return products

    def get_accessories(self, product_id: int) -> List[Product]:
        query = (
            "MATCH (p:Product {id: $pid})-[:RECOMMENDED_ACCESSORY]->(n:Product) "
            "RETURN n ORDER BY n.rating DESC LIMIT 4"
        )
        with self.driver.session() as session:
            result = session.run(query, pid=product_id)
            products = []
            for record in result:
                p = self._record_to_product(record)
                genre_res = session.run("MATCH (p:Product {id: $pid})-[:BELONGS_TO]->(g:Genre) RETURN g.name AS name", pid=p.id)
                p.genres = [r["name"] for r in genre_res]
                products.append(p)
            return products

    def get_genre_products(self, genre: str) -> List[Product]:
        query = (
            "MATCH (g:Genre) WHERE toLower(g.name) = toLower($genre) "
            "MATCH (n:Product)-[:BELONGS_TO]->(g) "
            "RETURN n ORDER BY n.rating DESC"
        )
        with self.driver.session() as session:
            result = session.run(query, genre=genre)
            products = []
            for record in result:
                p = self._record_to_product(record)
                genre_res = session.run("MATCH (p:Product {id: $pid})-[:BELONGS_TO]->(g:Genre) RETURN g.name AS name", pid=p.id)
                p.genres = [r["name"] for r in genre_res]
                products.append(p)
            return products

    def get_brand_products(self, brand: str) -> List[Product]:
        query = (
            "MATCH (n:Product) WHERE toLower(n.brand) = toLower($brand) "
            "RETURN n ORDER BY n.rating DESC"
        )
        with self.driver.session() as session:
            result = session.run(query, brand=brand)
            products = []
            for record in result:
                p = self._record_to_product(record)
                genre_res = session.run("MATCH (p:Product {id: $pid})-[:BELONGS_TO]->(g:Genre) RETURN g.name AS name", pid=p.id)
                p.genres = [r["name"] for r in genre_res]
                products.append(p)
            return products
