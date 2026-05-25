"""Generate client-facing business summary PDF (non-technical)."""

from __future__ import annotations

from pathlib import Path

from fpdf import FPDF

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "SoundForge_AI_Client_Summary.pdf"


class ClientPDF(FPDF):
    def __init__(self):
        super().__init__()
        self.set_margins(18, 18, 18)
        self.set_auto_page_break(auto=True, margin=20)

    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(90, 60, 180)
        self.cell(0, 7, "SoundForge AI - Client Business Summary", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(210, 210, 220)
        self.line(18, 14, 192, 14)
        self.ln(3)

    def footer(self):
        self.set_y(-14)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 8, f"Page {self.page_no()}", align="C")

    def write_section(self, title: str):
        self.ln(4)
        self.set_x(self.l_margin)
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(35, 35, 55)
        self.multi_cell(self.epw, 7, title)
        self.ln(1)

    def write_subsection(self, title: str):
        self.ln(2)
        self.set_x(self.l_margin)
        self.set_font("Helvetica", "B", 10.5)
        self.set_text_color(55, 55, 85)
        self.multi_cell(self.epw, 6, title)
        self.ln(0.5)

    def write_body(self, text: str):
        self.set_x(self.l_margin)
        self.set_font("Helvetica", "", 10)
        self.set_text_color(25, 25, 25)
        self.multi_cell(self.epw, 5.2, text)
        self.ln(1)

    def write_bullet(self, text: str):
        self.set_x(self.l_margin)
        self.set_font("Helvetica", "", 10)
        self.set_text_color(25, 25, 25)
        self.multi_cell(self.epw, 5.2, f"- {text}")

    def write_impact(self, text: str):
        self.set_x(self.l_margin)
        self.set_font("Helvetica", "B", 9.5)
        self.set_text_color(20, 100, 45)
        self.multi_cell(self.epw, 5, f"Business impact: {text}")
        self.ln(1)


def build_pdf() -> None:
    pdf = ClientPDF()
    pdf.add_page()

    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(50, 30, 120)
    pdf.multi_cell(pdf.epw, 9, "SoundForge AI")
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(70, 70, 90)
    pdf.multi_cell(pdf.epw, 6, "AI-Powered Musical Instrument Store")
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "I", 10)
    pdf.multi_cell(pdf.epw, 5, "Client summary for business review (non-technical)")
    pdf.ln(3)

    pdf.write_section("1. Executive Summary")
    pdf.write_body(
        "SoundForge AI is a complete online store demo for selling musical instruments. "
        "It combines a modern shopping website with artificial intelligence so customers "
        "can find, compare, and buy the right instrument faster."
    )
    pdf.write_body(
        "This document explains what has been built, how each feature supports revenue, "
        "and the overall business value for your review."
    )

    pdf.write_section("2. Business Problems We Solve")
    pdf.write_bullet("Customers leave when search is too hard -> lost sales")
    pdf.write_bullet("Too many similar products -> abandoned carts")
    pdf.write_bullet("No expert available 24/7 -> missed leads and higher support cost")
    pdf.write_bullet("Basic product pages -> lower trust and lower conversion")
    pdf.write_bullet("No personal guidance -> wrong purchases and returns")

    pdf.write_section("3. What Has Been Delivered")
    pdf.write_body(
        "A working demo with 10 sample instruments across Guitars, Keyboards, Drums, "
        "Strings, Studio gear, and Indian Classical music."
    )
    pdf.write_body(
        "Includes storefront, product pages, AI assistant, smart search, compare tool, "
        "and recommendation engine."
    )

    pdf.write_section("4. Features and Revenue / Business Impact")

    features = [
        (
            "Product Catalog and Storefront",
            "Browse instruments with images, prices, ratings, and categories.",
            "Professional store ready for demos. More browsing increases purchase opportunity.",
        ),
        (
            "Rich Product Detail Pages",
            "Specs, reviews, audio sample, and interactive preview on each product.",
            "Customers decide faster. Fewer returns. Better conversion on high-value items.",
        ),
        (
            "Interactive Product Preview",
            "Customers rotate and zoom the product like in a showroom.",
            "Premium experience supports stronger brand and pricing power.",
        ),
        (
            "AI Shopping Assistant",
            "Answers questions, compares products, and suggests alternatives 24/7. "
            "Knows the product being viewed. Shows clickable cards with image, price, and rating.",
            "Virtual sales expert. Higher conversion, larger basket size, lower support cost.",
        ),
        (
            "Smart Semantic Search",
            "Understands natural language such as best guitar for beginners under 20000.",
            "Captures buyers who would otherwise leave. More qualified traffic converts to sales.",
        ),
        (
            "Voice Search",
            "Customers can speak instead of type.",
            "Better mobile experience and more engagement.",
        ),
        (
            "Product Comparison",
            "Side-by-side specs plus AI summary of best fit.",
            "Speeds serious buyer decisions and reduces checkout drop-off.",
        ),
        (
            "AI Recommendation Engine",
            "Suggestions by budget, skill level, and music genre.",
            "Strong for beginners and gift buyers. Can power marketing landing pages.",
        ),
        (
            "Audio Preview",
            "Listen to instrument samples on product pages.",
            "Reduces buyer regret and returns in music retail.",
        ),
        (
            "English and Hindi Interface",
            "Store supports both languages.",
            "Broader reach across India and more inclusive shopping.",
        ),
        (
            "Recently Viewed and Compare List",
            "Remembers viewed products and supports two-product compare.",
            "Brings customers back and supports high-value purchase decisions.",
        ),
    ]

    for title, desc, impact in features:
        pdf.write_subsection(title)
        pdf.write_body(desc)
        pdf.write_impact(impact)

    pdf.add_page()
    pdf.write_section("5. How AI Helps Sales")
    pdf.write_body("The AI works like a store expert who knows every product, price, and review.")
    pdf.write_bullet("Customer asks in plain language")
    pdf.write_bullet("System finds best matching products")
    pdf.write_bullet("Assistant answers using real catalog data")
    pdf.write_bullet("Customer clicks recommendations and continues shopping")
    pdf.write_body(
        "Outcome: faster decisions, more confidence, and more completed purchases without extra staff."
    )

    pdf.write_section("6. Expected Business Outcomes")
    pdf.write_subsection("Revenue")
    pdf.write_bullet("Higher conversion from guided shopping")
    pdf.write_bullet("Higher average order value from upsell and compare flows")
    pdf.write_bullet("More sales from 24/7 assistance")
    pdf.write_subsection("Cost Savings")
    pdf.write_bullet("Fewer repetitive support calls")
    pdf.write_bullet("One assistant serves unlimited customers")
    pdf.write_subsection("Customer Experience")
    pdf.write_bullet("Faster discovery and personalised help")
    pdf.write_bullet("Clear comparisons reduce buyer regret")
    pdf.write_subsection("Growth")
    pdf.write_bullet("Strong demo for investors and partners")
    pdf.write_bullet("Ready to add real inventory and payments")

    pdf.write_section("7. Demo Product Range")
    for line in [
        "Yamaha FG800 Acoustic Guitar (Guitars) - INR 18,999",
        "Fender Player Stratocaster (Guitars) - INR 74,999",
        "Yamaha P-45 Digital Piano (Keyboards) - INR 32,999",
        "Pearl Export Drum Kit (Drums) - INR 54,999",
        "Stentor Student II Violin (Strings) - INR 12,499",
        "Shure SM7B Microphone (Studio) - INR 32,999",
        "Korg Minilogue XD Synth (Keyboards) - INR 62,999",
        "Professional Tabla Set (Indian Classical) - INR 8,999",
        "Paloma Harmonium (Indian Classical) - INR 14,999",
        "Ibanez SR400E Bass Guitar (Guitars) - INR 42,999",
    ]:
        pdf.write_bullet(line)
    pdf.write_body("Sample demo data. Can be replaced with your real catalog.")

    pdf.write_section("8. Sample Customer Journey")
    pdf.write_body(
        "Home -> Search keyboard for beginners -> Open product page -> Listen to audio -> "
        "Ask AI for cheaper options -> Click recommendation -> Compare -> Buy with confidence."
    )

    pdf.write_section("9. Project Status - Complete")
    pdf.write_bullet("Catalog, listing, and detail pages")
    pdf.write_bullet("AI chat with product context and product cards in chat")
    pdf.write_bullet("Semantic search, voice search, compare, and recommendations")
    pdf.write_bullet("English / Hindi UI and local demo environment")

    pdf.write_section("10. Suggested Next Steps")
    pdf.write_bullet("Import real catalog and images")
    pdf.write_bullet("Add payment gateway")
    pdf.write_bullet("Customer accounts and order history")
    pdf.write_bullet("Admin panel and analytics dashboard")

    pdf.write_section("11. Conclusion")
    pdf.write_body(
        "SoundForge AI transforms a basic catalog into an intelligent sales platform. "
        "It is ready to demonstrate today and can grow into a full commercial product "
        "with clear impact on revenue, customer satisfaction, and operating cost."
    )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(OUTPUT))
    print(f"PDF created: {OUTPUT}")


if __name__ == "__main__":
    build_pdf()
