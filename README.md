# Twiggy + Genie — AI Food Ordering MVP
opening link  https://twiggy-ai-food-ordering-project.onrender.com


A runnable MVP with three parts:
- **Commerce backend:** FastAPI + SQLite catalogue, carts, orders and delivery estimates.
- **MCP server:** exposes the same backend as MCP tools for external MCP-capable assistants.
- **Genie web agent:** a responsive browser chat interface using the same backend.

## Setup
Python 3.11+ recommended.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000 (API docs: /docs).

## Start MCP server
In another terminal, from this project folder:
```bash
python mcp_server.py
```
MCP uses stdio transport. Configure your MCP client with the absolute path:
```json
{
  "mcpServers": {
    "twiggy": {
      "command": "python",
      "args": ["ABSOLUTE_PATH_TO_PROJECT/mcp_server.py"],
      "env": {"TWIGGY_API_URL": "http://127.0.0.1:8000"}
    }
  }
}
```
Keep the backend running while using MCP tools.

## MCP tools
`search_food`, `get_food_catalogue`, `add_to_cart`, `view_cart`, `place_order`, `get_order_status`.

## Safety and limitations
- Seeded food data and delivery estimates are fictional demo data.
- No real restaurant, delivery partner or payment gateway is connected.
- Allergen-sensitive searches fail closed: if allergen data is incomplete, the dish is excluded.
- An order cannot be placed unless `confirmed=true`. The web agent asks the user to type **confirm order**.
- This MVP uses deterministic natural-language preference extraction. It is intentionally reliable for the stated demo prompt, but not a production-grade general-purpose language model agent.

## Suggested demo prompt
“Order something spicy under ₹300 that arrives in 30 minutes, no peanuts, I'm vegetarian.”
Expected matching dishes include Spicy Veg Biryani, Chilli Garlic Noodles and Mushroom Pepper Fry. Peanut Masala Bowl is excluded; items with unknown allergen data are excluded.
