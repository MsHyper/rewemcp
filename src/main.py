import rewerse
from mcp.server import MCPServer
from rewerse import Rewerse

mcp = MCPServer("rewe")
client = Rewerse(cert="C:/Users/techn/PycharmProjects/rewemcp/certificate.pem", key="C:/Users/techn/PycharmProjects/rewemcp/private.key")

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
def getProductDetails(marked_id: str,product_id:str)-> dict:
    product =client.get_product_by_id(marked_id,product_id)
    #maybe keep attribut as optional
    popList(product, ["depositLabel b",
                      "depositLabel",
                      "attributs",
                      "orderLimit",
                      "categories",
                      "detailsViewRequired",
                      "articleId",
                      "advertisement",
                      "regulatedProductName",
                      "tradeItemMarketingMessage",
                      "additionalImageURLs",
                      "qsCertificationMark",
                      ])
    nutritionFact = product.get("nutritionFacts", None)
    nutritionInformationString = "Energie 285kJ/68kcal Fett 3.9g davon gesättigteFettsäuren 2,4g Kohlenhydrate 4.9g davon Zucker 4.9g"
    if(nutritionFact):
        print()
    return product

def popList(jsonElement: dict, attributes: list):
    for a in attributes:
        jsonElement.pop(a, None)
if __name__ == "__main__":
    print(getProductDetails("240817", "197872"))
    #mcp.run()