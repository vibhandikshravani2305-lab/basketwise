"""Design tokens, categories, and application constants for BasketWise AI."""

APP_NAME = "BasketWise AI"
APP_TAGLINE = "Know What Your Groceries Really Cost."
CURRENCY_SYMBOL = "₹"

# Fintech color palette: Deep Forest Green, Soft Beige, Crisp White, Soft Mint
PALETTE = {
    "forest": "#143D2B",
    "forest_mid": "#1E563D",
    "forest_soft": "#2E7D5B",
    "mint_bg": "#E3F4EB",
    "mint_border": "#BFE3D0",
    "mint_accent": "#4FA87E",
    "beige_bg": "#F6F3EC",
    "beige_alt": "#EFEAE0",
    "card_bg": "#FFFFFF",
    "border": "#E5DFD3",
    "text_primary": "#1A2420",
    "text_secondary": "#55645D",
    "text_muted": "#7A8780",
    "rise": "#B84A39",
    "rise_bg": "#FBECE9",
    "drop": "#1F7A52",
    "drop_bg": "#E3F4EB",
    "neutral": "#5B6762",
    "neutral_bg": "#EEF0EE",
    "amber": "#C47D34",
    "amber_bg": "#FBF2E6",
    "chart_series": [
        "#143D2B",
        "#2E7D5B",
        "#58A882",
        "#C47D34",
        "#8B9D93",
        "#D4B483",
    ],
}

CATEGORIES = [
    "Staples & Grains",
    "Cooking Oils & Ghee",
    "Dairy & Eggs",
    "Fresh Produce",
    "Packaged & Beverages",
    "Spices & Condiments",
    "Snacks & Household",
]

CATEGORY_COLORS = {
    "Staples & Grains": "#143D2B",
    "Cooking Oils & Ghee": "#C47D34",
    "Dairy & Eggs": "#2E7D5B",
    "Fresh Produce": "#58A882",
    "Packaged & Beverages": "#7D9187",
    "Spices & Condiments": "#B84A39",
    "Snacks & Household": "#9E8C72",
}

DEMO_CPI_NOTE = (
    "Demo Data: The official India CPI benchmark series shown here is illustrative "
    "sample data modeled after typical MoSPI headline & food inflation ranges "
    "(not a live government API feed)."
)

DEMO_DATASET_NOTE = (
    "Sample household data (Jan 2026 – Dec 2026) is pre-loaded for demonstration. "
    "Upload a receipt or add products to update your personal basket in real time."
)
