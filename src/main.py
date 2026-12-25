import rewerse
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from rewerse import Rewerse
from pathlib import Path
from typing import Literal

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
            query: Search query for example (PLZ, city, street, market name, etc.), can also be combined

        Returns:
            List of matching markets

        wwIdent is later used to query products in a specific market. ProductSearch only works for markets with hasPickup=true, otherwise suggest the user a
        market nearby which has picup when asked to query specific products. If possible me more specific to get less results.
    """
    markets = runQueryWithCatch(lambda: client.market_search(search_query))
    for market in markets:
        popList(market, ["location", "openingStatus", "phone", "openingInfo", "category"])
    return markets

@mcp.tool()
def searchForProducts(search_query: str, market_id: str, page: int=1,*, filters: list[str] | None = [], sort: Literal["PRICE_ASC", "PRICE_DESC", "TOPSELLER_DESC"] | None = None) -> dict:
    """Search for products in a market.
    Every search contains 10 elements, more can be requested by ajusting the page number. The product_id of every product can later be used for getProductDetails

        Args:
            market_id: marked_id is the wwIdent from seachForMarket
            search_query: Search query (can be used just as any other shopping site)
            page: Page number (1-indexed)
            filters: You can filter by brand or specified attributes. All known attributes are:
            "discounted", "organic", "vegan", "vegetarian", "glutenfree", "lactosefree", "regional", "new", "lowestprice", "cool", "frozen"
            Watch out for "discounted", it only contains online offers, offers that apply in store wont show up
            List of filters, one entry per attribute or brand, e.g.
            ["attribute=discounted", "attribute=organic", "brand=REWE Bio"]
            Products must match all attributes. Multiple brands mean any of them.
            Brand names are case-sensitive and must be exact. If unsure, put the brand in search_query instead.
            sort: by default this search is sorted by relevance, for more specific ordering either use "PRICE_ASC", "PRICE_DESC" or "TOPSELLER_DESC".
            Price means the actual article price, not the price per unit so the first entry when ordering by PRICE_ASC doesnt have to be the cheapest per unit.
            ALSO "PRICE_ASC" often puts unrelated products at the top, for most searches default is just fine.

        Returns:
            Product search results with pagination info"""
    parts = list(filters or [])
    if sort:
            parts.append(f"sorting={sort}")
    api_filters = ["&".join(parts)] if parts else None
    products = runQueryWithCatch(lambda: client.get_products(market_id, search_query, page=page, objects_per_page=10, filters=api_filters))
    
    for product in products["products"]:
       popList(product,["depositLabel", "attributes", "orderLimit", "detailsViewRequired", "advertisment", "categories", "articleId", "advertisement"])
       if(product["listing"]):
           popList(product["listing"], ["listingId", "listingVersion", "totalRefundPrice"])
           price = product["listing"].get("currentRetailPrice", None)
           product["listing"].pop("currentRetailPrice", None)
           product["listing"].update({"currentRetailPriceCt": price})
    products.pop("searchTerm", None)

    products["pagination"].pop("objectsPerPage", None)
    return products


@mcp.tool()
def getProductDetails(market_id: str,product_id:str)-> dict:
    """Get more specific product information. 240817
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
    product = runQueryWithCatch(lambda: client.get_product_by_id(market_id,product_id))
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
        product["listing"].update({"currentRetailPriceCt": product["listing"]["currentRetailPrice"]})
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

def runQueryWithCatch(fun) -> dict:
    try:
        return fun()
    except rewerse.RewerseError as e:
        raise ToolError(f"REWE API error: {e}. If this is a 429, don't retry now, you got rate limited.") from e
if __name__ == "__main__":
    mcp.run()