# REWEMCP
A simple MCP server written in Python that brings REWE product search to your MCP client, like Claude or Codex. It is built on [rewerse](https://github.com/ByteSizedMarius/rewerse-engineering), an unofficial client for the REWE API.

To use this project you need to bring your own `certificate.pem` and `private.key` as explained [here](https://github.com/ByteSizedMarius/rewerse-engineering/tree/main/docs)

## Quickstart
1. Install [uv](https://docs.astral.sh/uv/)
2. Clone this repo:
    ```
   git clone https://github.com/MsHyper/rewemcp.git
   ```
3. Put `certificate.pem` and `private.key` into `rewemcp/src/`
4. Add the server to your MCP client (replace `/path/to/rewemcp` with your path):

   **Claude Code**
   ```
   claude mcp add rewe -- uv run --directory /path/to/rewemcp python src/main.py
   ```

   **Codex**
   ```
   codex mcp add rewe -- uv run --directory /path/to/rewemcp python src/main.py
   ```

   **Antigravity CLI**
   ```
   agy mcp add rewe -- uv run --directory /path/to/rewemcp python src/main.py
   ```

   **Other clients (JSON config)**
   ```json
   {
     "mcpServers": {
       "rewe": {
         "command": "uv",
         "args": ["run", "--directory", "/path/to/rewemcp", "python", "src/main.py"]
       }
     }
   }
   ```
   This is for clients like Claude Desktop which use a JSON config file. 

## Tools
- `searchForMarket`: find REWE markets by city, postcode or anything else
- `searchForProducts`: search a market's products, with filters and sorting, only works on markets with pickup
- `getProductDetails`: get more information on a product like nutrition facts

## Disclaimer
This project is unofficial and not related to REWE in any way.