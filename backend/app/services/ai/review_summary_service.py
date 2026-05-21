"""Rule-based review summary (works without LLM)."""


class ReviewSummaryService:
    POSITIVE_WORDS = {"great", "excellent", "love", "amazing", "perfect", "quality", "recommend", "best"}
    NEGATIVE_WORDS = {"bad", "poor", "disappointing", "cheap", "broken", "return", "worst", "noisy"}

    def summarize(self, reviews) -> str:
        if not reviews:
            return "No reviews yet."

        avg_rating = sum(r.rating for r in reviews) / len(reviews)
        all_text = " ".join(r.content.lower() for r in reviews)
        positive = sum(1 for w in self.POSITIVE_WORDS if w in all_text)
        negative = sum(1 for w in self.NEGATIVE_WORDS if w in all_text)

        sentiment = "mostly positive" if positive >= negative else "mixed"
        if avg_rating >= 4.5:
            sentiment = "highly praised"
        elif avg_rating < 3.5:
            sentiment = "mixed with some concerns"

        return (
            f"{len(reviews)} reviews, average {avg_rating:.1f}/5. "
            f"Customers report this product is {sentiment}. "
            f"Recent highlight: \"{reviews[0].title}\" — {reviews[0].content[:120]}..."
        )
