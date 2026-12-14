from mcp.server import MCPServer
from rewerse import Rewerse

mcp = MCPServer("Demo")
client = Rewerse(cert="certificate.pem", key="private.key")

@mcp.tool()
def searchForMarket(searchQuery: str) -> list:
    """Search for REWE markets.

        Args:
            query: Search query (PLZ, city, street, market name, etc.)

        Returns:
            List of matching markets

        wwIdent is later used to query products in a specific market.
    """
    markets = client.market_search(searchQuery)
    for market in markets:
        market.pop("location")
        market.pop("openingStatus")
        market.pop("serviceFlags")
        market.pop("phone")
        market.pop("openingInfo")
        market.pop("category")
    return markets

@mcp.tool()
def searchForProducts(search_query: str, market_id: str, page: int, objects_per_page=30, filters: list[str] | None = None,) -> dict:
    """Search for products in a market.

        Args:
            market_id: The market ID
            search: Search query
            page: Page number (1-indexed)
            objects_per_page: Results per page
            filters: Product filters (e.g., ["attribute=vegan", "attribute=organic"])

        Returns:
            Product search results with pagination info"""

    products = client.get_products(market_id, search_query, page=page, objects_per_page=objects_per_page, filters=filters)
    return products

if __name__ == "__main__":
    #ReweCenter
    wwID = 240817
    markets = searchForMarket("REWE Center Darmstadt")
    print(markets)
