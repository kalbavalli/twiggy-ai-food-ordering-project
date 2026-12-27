import re, json
from sqlmodel import Session, select
from .models import Food, Cart, Order

SEED = [
 ("Paneer Tikka Roll","Smoky paneer, onion and mint chutney wrap",189,True,3,22,"paneer,wheat wrap,onion,mint,yogurt","milk,wheat",True,"🌯"),
 ("Spicy Veg Biryani","Aromatic rice with vegetables and chilli masala",229,True,4,28,"rice,carrot,beans,peas,chilli","",True,"🍛"),
 ("Chilli Garlic Noodles","Wok-tossed noodles with garlic and chilli",199,True,4,25,"noodles,garlic,cabbage,carrot,chilli,soy","wheat,soy",True,"🍜"),
 ("Peanut Masala Bowl","Vegetable rice bowl with peanut topping",179,True,3,20,"rice,vegetables,peanuts,chilli","peanuts",True,"🥗"),
 ("Classic Veg Sandwich","Fresh vegetables, cheese and herb spread",149,True,1,18,"bread,cucumber,tomato,cheese","wheat,milk",True,"🥪"),
 ("Street Chaat","Tangy spicy chaat with crunchy topping",129,True,4,24,"potato,chickpeas,chutney,spice mix","unknown",False,"🥙"),
 ("Chicken Pepper Rice","Pepper rice with chicken",259,False,4,29,"rice,chicken,pepper","",True,"🍗"),
 ("Mushroom Pepper Fry","Peppery mushroom stir fry",169,True,4,26,"mushroom,onion,pepper,herbs","",True,"🍄")
]
def seed(s):
    if s.exec(select(Food)).first(): return
    for n,d,p,v,sp,dl,ing,allg,complete,emoji in SEED:
        s.add(Food(name=n,description=d,price=p,vegetarian=v,spice=sp,delivery=dl,ingredients=ing,allergens=allg,allergen_data_complete=complete,emoji=emoji))
    s.commit()
def fd(x):
    return {k:getattr(x,k) for k in ["id","name","description","price","vegetarian","spice","delivery","ingredients","allergens","allergen_data_complete","emoji","available"]}
def preferences(q):
    q=q.lower()
    p=re.search(r"(?:under|below|less than)\s*₹?\s*(\d+)",q)
    t=re.search(r"(?:within|under|in)\s*(\d+)\s*(?:minutes?|mins?)",q)
    allergens=[]
    for a in ["peanuts","peanut","milk","dairy","soy","wheat","gluten","eggs","egg"]:
        if re.search(r"\bno\s+"+a+r"\b|\bwithout\s+"+a+r"\b",q):
            allergens.append({"peanut":"peanuts","dairy":"milk","gluten":"wheat","egg":"eggs"}.get(a,a))
    return {"vegetarian":any(x in q for x in ["vegetarian","veg only","no meat"]),
            "max_price":int(p.group(1)) if p else None,
            "max_delivery":int(t.group(1)) if t else None,
            "spicy":any(x in q for x in ["spicy","hot","chilli","chili"]),
            "exclude_allergens":list(set(allergens))}
def search(s,p):
    out=[]
    for x in s.exec(select(Food)).all():
        if not x.available: continue
        if p.get("vegetarian") and not x.vegetarian: continue
        if p.get("max_price") is not None and x.price>p["max_price"]: continue
        if p.get("max_delivery") is not None and x.delivery>p["max_delivery"]: continue
        if p.get("spicy") and x.spice<3: continue
        excluded=p.get("exclude_allergens",[])
        if excluded:
            if not x.allergen_data_complete: continue
            hay=(x.allergens+","+x.ingredients).lower()
            if any(a in hay for a in excluded): continue
        out.append(fd(x))
    return out
def cart_view(s,sid):
    rows=s.exec(select(Cart).where(Cart.session_id==sid)).all()
    items=[]; total=0
    for r in rows:
        f=s.get(Food,r.food_id)
        if f:
            x=fd(f); x["quantity"]=r.quantity; x["line_total"]=f.price*r.quantity
            items.append(x); total+=x["line_total"]
    return {"items":items,"total":total,"currency":"INR"}
def add(s,sid,fid,qty=1):
    f=s.get(Food,fid)
    if not f or not f.available: raise ValueError("Food item unavailable")
    row=s.exec(select(Cart).where(Cart.session_id==sid,Cart.food_id==fid)).first()
    if row: row.quantity+=qty
    else: s.add(Cart(session_id=sid,food_id=fid,quantity=qty))
    s.commit(); return cart_view(s,sid)
def place(s,sid,confirmed):
    if not confirmed: raise PermissionError("Explicit user confirmation is required.")
    c=cart_view(s,sid)
    if not c["items"]: raise ValueError("Cart is empty.")
    o=Order(session_id=sid,items_json=json.dumps(c["items"]),total=c["total"])
    s.add(o)
    for r in s.exec(select(Cart).where(Cart.session_id==sid)).all(): s.delete(r)
    s.commit(); s.refresh(o)
    return {"order_id":o.id,"status":o.status,"total":o.total,"items":c["items"],"payment":"Demo only — no payment charged"}
