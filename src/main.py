import rewerse
from mcp.server import MCPServer
from rewerse import Rewerse
from pathlib import Path

BASE = Path(__file__).parent

client = Rewerse(
    cert=str(BASE / "certificate.pem"),
    key=str(BASE / "private.key"),
)
mcp = MCPServer("rewe")

@mcp.tool()
def searchForMarket(search_query: str) -> list:
    """Search for REWE markets.

        Args:
            query: Search query (PLZ, city, street, market name, etc.)

        Returns:
            List of matching markets

        wwIdent is later used to query products in a specific market.
    """
    markets = client.market_search(search_query)
    for market in markets:
        market.pop("location")
        market.pop("openingStatus")
        market.pop("serviceFlags")
        market.pop("phone")
        market.pop("openingInfo")
        market.pop("category")
    return markets

@mcp.tool()
def searchForProducts(search_query: str, market_id: str, page: int=1,*, filters: list[str] | None = None,) -> dict:
    """Search for products in a market.

        Args:
            market_id: The market ID
            search: Search query
            page: Page number (1-indexed)
            objects_per_page: Results per page
            filters: Product filters (e.g., ["attribute=vegan", "attribute=organic"])

        Returns:
            Product search results with pagination info"""

    products = client.get_products(market_id, search_query, page=page, objects_per_page=10, filters=filters)
    for product in products["products"]:
        product.pop("depositLabel")
        product.pop("attributes")
        product.pop("orderLimit")
        product.pop("detailsViewRequired")
        product.pop("advertisement")
        product.pop("categories")
    products.pop("searchTerm")
    products.get("pagination").pop("currentPage")
    return products

@mcp.tool()
def getProductDetails(market_id: str,product_id:str)-> dict:
    """Get more specific product information. 
        Args:
            - market_id: The wwIdent from searchForMarket
            - product_id: The productId from searchForProducts
    Returns:
        - product id, title and brand
        - attributes: labels set by rewe, a missing label means unknown
        - image url if available
        - information about discounts, loyalty bonuses, price in ct and grammage
        - a detailed description, if available
        - nutrition information per 100ml or 100g depending on the product
    
    Contains no ingredient or allergen data.
    """
    product =client.get_product_by_id(market_id,product_id)
    popList(product, ["depositLabel",
                      "orderLimit",
                      "categories",
                      "detailsViewRequired",
                      "articleId",
                      "advertisement",
                      "regulatedProductName",
                      "tradeItemMarketingMessage",
                      "additionalImageURLs",
                      "qsCertificationMark",
                      "featureBenefit"
                      ])
    to_remove = []
    if(product["attributes"]):
        for key, attribute in product["attributes"].items():
            if not attribute:
                to_remove.append(key)
    popList(product["attributes"], to_remove)
    nutritionFact = product.get("nutritionFacts", None)
    nutrition_facts_new = {
        "energyKcal": None,
        "fatG": None,
        "satFatG": None,
        "carbsG": None,
        "sugarG": None,
        "fiberG": None,
        "proteinG": None,
        "saltG": None
    } 
    if(product["listing"]):
        product["listing"].update({"currentRetailCt": product["listing"]["currentRetailPrice"]})
        popList(product["listing"], ["listingId", "listingVersion", "totalRefundPrice", "currentRetailPrice"])

    if(nutritionFact):
        for n in nutritionFact[0]["nutrientInformation"]:
            name = n["nutrientType"]
            amount = n.get("quantityContained", {})
            value = amount.get("value")
            unit = amount.get("uomShortText")
            if name == "Energie" and unit == "kcal":
                nutrition_facts_new["energyKcal"] = value
            if name == "Fett"and unit == "g":
                nutrition_facts_new["fatG"] = value
            if name == "Fett, davon gesättigte Fettsäuren" and unit == "g":
                nutrition_facts_new["satFatG"] = value
            if name == "Kohlenhydrate" and unit == "g":
                nutrition_facts_new["carbsG"] = value
            if name == "Kohlenhydrate, davon Zucker" and unit == "g":
                nutrition_facts_new["sugarG"] = value
            if name == "Ballaststoffe" and unit == "g":
                nutrition_facts_new["fiberG"] = value
            if name == "Eiweiß" and unit == "g":
                nutrition_facts_new["proteinG"] = value
            if name == "Salz" and unit == "g":
                nutrition_facts_new["saltG"] = value
    product.pop("nutritionFacts")
    product.update({"nutrientInformation": nutrition_facts_new})
    return product

def popList(jsonElement: dict, attributes: list):
    for a in attributes:
        jsonElement.pop(a, None)
if __name__ == "__main__":
    print(getProductDetails("240817", "197872"))
    #mcp.run()