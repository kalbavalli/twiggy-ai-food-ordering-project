"""Twiggy MCP server. Run the FastAPI backend before starting this process."""
import os, httpx
from mcp.server.fastmcp import FastMCP
API=os.getenv("TWIGGY_API_URL","http://127.0.0.1:8000")
mcp=FastMCP("Twiggy Food Ordering")
def call(method,path,**kwargs):
    with httpx.Client(base_url=API,timeout=20) as c:
        r=c.request(method,path,**kwargs); r.raise_for_status(); return r.json()
@mcp.tool()
def search_food(vegetarian:bool=False,max_price:int|None=None,max_delivery:int|None=None,spicy:bool=False,exclude_allergens:list[str]|None=None)->dict:
    """Search menu with dietary, budget, delivery and allergen filters. Unknown allergen data is excluded for allergen-sensitive searches."""
    return call("POST","/api/search",json={"vegetarian":vegetarian,"max_price":max_price,"max_delivery":max_delivery,"spicy":spicy,"exclude_allergens":exclude_allergens or []})
@mcp.tool()
def get_food_catalogue()->list:
    """Get catalogue including ingredients, allergens and delivery estimates."""
    return call("GET","/api/menu")
@mcp.tool()
def add_to_cart(session_id:str,food_id:int,quantity:int=1)->dict:
    """Add an available dish to a session cart."""
    return call("POST",f"/api/cart/{session_id}/items",json={"food_id":food_id,"quantity":quantity})
@mcp.tool()
def view_cart(session_id:str)->dict:
    """View cart items and total."""
    return call("GET",f"/api/cart/{session_id}")
@mcp.tool()
def place_order(session_id:str,confirmed:bool=False)->dict:
    """Place order only after explicit user confirmation. Demo does not charge payment."""
    return call("POST","/api/orders",json={"session_id":session_id,"confirmed":confirmed})
@mcp.tool()
def get_order_status(order_id:int)->dict:
    """Get order status."""
    return call("GET",f"/api/orders/{order_id}")
if __name__=="__main__":mcp.run(transport="stdio")
