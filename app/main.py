from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlmodel import Session, select
from pathlib import Path
from pydantic import BaseModel, Field
from .database import engine, init_db, session_scope
from .models import Food, Order, Cart
from .core import seed, fd, preferences, search, cart_view, add, place

app=FastAPI(title="Twiggy Commerce API",version="1.0")
STATIC=Path(__file__).parent/"static"
app.mount("/static",StaticFiles(directory=STATIC),name="static")
@app.on_event("startup")
def startup():
    init_db()
    with Session(engine) as s: seed(s)
@app.get("/")
def home(): return FileResponse(STATIC/"index.html")
@app.get("/health")
def health(): return {"status":"ok"}
@app.get("/api/menu")
def menu(s:Session=Depends(session_scope)): return [fd(x) for x in s.exec(select(Food)).all()]
class SearchBody(BaseModel):
    vegetarian:bool=False
    max_price:int|None=None
    max_delivery:int|None=None
    spicy:bool=False
    exclude_allergens:list[str]=Field(default_factory=list)
@app.post("/api/search")
def api_search(p:SearchBody,s:Session=Depends(session_scope)):
    rows=search(s,p.model_dump()); return {"items":rows,"count":len(rows)}
@app.get("/api/cart/{sid}")
def get_cart(sid:str,s:Session=Depends(session_scope)): return cart_view(s,sid)
class AddBody(BaseModel):
    food_id:int
    quantity:int=Field(default=1,ge=1,le=20)
@app.post("/api/cart/{sid}/items")
def add_item(sid:str,b:AddBody,s:Session=Depends(session_scope)):
    try:return add(s,sid,b.food_id,b.quantity)
    except ValueError as e:raise HTTPException(400,str(e))
class OrderBody(BaseModel):
    session_id:str
    confirmed:bool=False
@app.post("/api/orders")
def order(b:OrderBody,s:Session=Depends(session_scope)):
    try:return place(s,b.session_id,b.confirmed)
    except (ValueError,PermissionError) as e:raise HTTPException(400,str(e))
@app.get("/api/orders/{oid}")
def order_status(oid:int,s:Session=Depends(session_scope)):
    o=s.get(Order,oid)
    if not o:raise HTTPException(404,"Order not found")
    return {"order_id":o.id,"status":o.status,"total":o.total}
class ChatBody(BaseModel):
    session_id:str
    message:str
@app.post("/api/genie/chat")
def chat(b:ChatBody,s:Session=Depends(session_scope)):
    q=b.message.lower()
    if any(x in q for x in ["confirm order","place order","confirm and place"]):
        try:
            o=place(s,b.session_id,True)
            return {"reply":f"Order #{o['order_id']} confirmed. Total ₹{o['total']}. No payment charged.","order":o}
        except Exception as e:return {"reply":str(e)}
    if "cart" in q or "checkout" in q:
        c=cart_view(s,b.session_id);return {"reply":f"Cart total ₹{c['total']}.","cart":c}
    p=preferences(b.message); rows=search(s,p)
    if not rows:return {"reply":"No menu item meets every condition. I will not relax dietary or allergen restrictions. You can change the budget or delivery time.","items":[]}
    return {"reply":f"Found {len(rows)} matching dishes. Choose one to add. I will ask for confirmation before ordering.","items":rows[:6]}
@app.post("/api/genie/add/{sid}/{fid}")
def genie_add(sid:str,fid:int,s:Session=Depends(session_scope)):
    try:return {"reply":"Added to cart. Type 'show cart' to review; type 'confirm order' only when ready.","cart":add(s,sid,fid)}
    except ValueError as e:raise HTTPException(400,str(e))
