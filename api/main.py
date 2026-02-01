from bson import ObjectId
from fastapi import FastAPI, Depends, HTTPException
import socket
from models import Offer
from models import Game
from pymongo import MongoClient

app = FastAPI()


#mongodb
#status check
def get_current_user():
    return {"id": "user123"}


client = MongoClient("mongodb://db:27017")
db = client["game_db"]
offers = db["offers"]
games = db["games"]

def serialize_doc(doc):
    if not doc:
        return None
    doc = dict(doc)
    doc["_id"] = str(doc["_id"])
    return doc


@app.get("/status")
def health():
    return {"status": "ok", "container": socket.gethostname()}

#add games
#get games
#update a game/offer?
#make an offer
#add ecxption
#view offers
#accept or reject offers
@app.post("/games")
def add_game(game: Game, user=Depends(get_current_user)):
    game_dict = game.dict()
    game_dict["owner_id"] = user["id"]
    result = games.insert_one(game_dict)
    game_dict["_id"] = str(result.inserted_id) 
    return game_dict

#real quick note.
#i had this endpoint named like the one above.. oh lord
#i love coding
@app.get("/games/all")
def all_games():
    cursor = games.find()
    return [serialize_doc(g) for g in cursor]

@app.post("/offers")
def create_offer(offer: Offer, user=Depends(get_current_user)):
    offer_dict = offer.dict()
    offer_dict["from_user_id"] = user["id"]
    result = offers.insert_one(offer_dict)
    offer_dict["_id"] = str(result.inserted_id)
    return offer_dict

@app.get("/offers/incoming")
def incoming_offers(user=Depends(get_current_user)):
    cursor = offers.find({"to_user_id": user["id"]})
    return [serialize_doc(o) for o in cursor]


@app.put("/offers/{offer_id}")
def update_offer(offer_id: str, status: str, user=Depends(get_current_user)):
    offer = offers.find_one({"_id": ObjectId(offer_id)})
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")
    if offer["to_user_id"] != user["id"]:
        raise HTTPException(status_code=403, detail="Not your offer")
    offers.update_one({"_id": ObjectId(offer_id)}, {"$set": {"status": status}})
    offer["_id"] = str(offer["_id"])  # keep _id as string
    offer["status"] = status
    return offer