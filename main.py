from src.models import Player, Level, Prize, LevelPrize, PlayerLevel
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi import FastAPI, Body, HTTPException, Response, status
from fastapi.responses import JSONResponse

SQLALCHEMY_DATABASE_URL = "postgresql://valeron:rfk,fcf@172.22.1.3/test"

engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(autoflush=False, bind=engine)
db = SessionLocal()

app = FastAPI()

@app.post('/player')
def create_task(data=Body()):    
    player = Player(name=data['name'])
    
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content=player.create(db),
    )

@app.post('/level')
def create_level(data=Body()):    
    level = Level(title=data['title'], 
                  order=data['order'])
    
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content=level.create(db),
    )

@app.post('/prize')
def create_prize(data=Body()):    
    prize = Prize(title=data['title'])
    
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content=prize.create(db)
    )

@app.post('/level_prize')
def create_level_prize(data=Body()):    
    level = db.query(Level).filter(Level.id==data["level"]).first()
    prize = db.query(Prize).filter(Prize.id==data["prize"]).first()
    
    level_prize = LevelPrize(received=data['received'], level=level, prize=prize)

    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content=level_prize.create(db)
    )


@app.post('/level_player')
def player_level(data=Body()):
    player = db.query(Player).filter(Player.id==data["player"]).first()
    level = db.query(Level).filter(Level.id==data["level"]).first()

    player_level = PlayerLevel(completed=data["completed"],
                                    is_completed=data["is_completed"],
                                    score=data["score"], 
                                    level=level,
                                    player=player
                               )
            
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content=player_level.create(db),
    )


