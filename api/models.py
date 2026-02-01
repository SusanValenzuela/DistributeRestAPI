from pydantic import BaseModel

#games and offers 
#offer -> gameid, requested game. offered game, status
#games -> id, owner_id, title

class Game(BaseModel):
    title: str

class Offer(BaseModel):
    from_user_id: str = ""
    to_user_id: str
    offered_game: str
    requested_game: str
    status: str = "pending"