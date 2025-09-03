import sqlalchemy.orm as orm
import uuid
import csv
from sqlalchemy import Column, Integer, String, ForeignKey, UUID, Date, Boolean
from typing import List
from sqlalchemy.orm.collections import attribute_keyed_dict

class Base(orm.DeclarativeBase): pass

class Player(Base): 
    __tablename__ = "player"
    id: orm.Mapped[int] = orm.mapped_column(Integer, primary_key=True)
    name:orm.Mapped[str] = orm.mapped_column(String(100), index=True, unique=True)


    prizes: orm.Mapped[List["Prize"]] = orm.relationship(
        secondary="player_prize", back_populates="players"
    )
    
    prize_associations: orm.Mapped[List["PlayerPrize"]] = orm.relationship(
        back_populates="player"
    )

    levels: orm.Mapped[List["Level"]] = orm.relationship(
        secondary="player_level", back_populates="players"
    )
    
    level_associations: orm.Mapped[List["PlayerLevel"]] = orm.relationship(
        back_populates="player",
        collection_class=attribute_keyed_dict("is_complete"),
    )

    def export_csv(self, db):
        players = db.query(Player.id, Player.name, Level.title, PlayerLevel.is_completed, Prize.title)\
        .join(Player.levels)\
        .join(PlayerLevel)\
        .join(Player.prizes)\
        .filter(Player.id == PlayerLevel.player_id)\
        .all()


        with open('export.csv', 'w') as file:
            outcsv = csv.writer(file, delimiter=',',quotechar='"', quoting = csv.QUOTE_MINIMAL)

            for player in players:    
                outcsv.writerow(player)

    def create(self, db):
        db.add(self)
        db.commit()
        return self.id

class Level(Base):  
    __tablename__ = "level"
    id: orm.Mapped[int] = orm.mapped_column(Integer, primary_key=True)
    title:orm.Mapped[str] = orm.mapped_column(String(100), index=True, unique=True)
    order: orm.Mapped[int] = Column(Integer, default=0)

    def create(self, db):
        db.add(self)
        db.commit()
        return self.id

    players: orm.Mapped[List["Player"]] = orm.relationship(
        secondary="player_level", back_populates="levels"
    )

    player_associations: orm.Mapped[List["PlayerLevel"]] = orm.relationship(
        back_populates="level"
    )

    prizes: orm.Mapped[List["Prize"]] = orm.relationship(
        secondary="level_prize", back_populates="levels"
    )

    prize_associations: orm.Mapped[List["LevelPrize"]] = orm.relationship(
        back_populates="level"
    )

class PlayerPrize(Base):
    __tablename__ = "player_prize"
    id = Column(UUID(as_uuid=True), primary_key=True, index=True, default=uuid.uuid4())
    player_id = orm.mapped_column(ForeignKey("player.id"), primary_key=True)
    prize_id = orm.mapped_column(ForeignKey("prize.id"), primary_key=True)    

    prize: orm.Mapped["Prize"] = orm.relationship(back_populates="player_associations")    
    player: orm.Mapped["Player"] = orm.relationship(back_populates="prize_associations")


class LevelPrize(Base): 
    __tablename__ = "level_prize"
    id = Column(UUID(as_uuid=True), primary_key=True, index=True, default=uuid.uuid4())
    level_id = orm.mapped_column(ForeignKey("level.id"), primary_key=True)
    prize_id = orm.mapped_column(ForeignKey("prize.id"), primary_key=True)    
    
    prize: orm.Mapped["Prize"] = orm.relationship(back_populates="level_associations")    
    level: orm.Mapped["Level"] = orm.relationship(back_populates="prize_associations")

    received = Column(Date)

    def create(self, db):
        db.add(self)
        db.commit()
        return str(self.id)
        

class PlayerLevel(Base): 
    __tablename__ = "player_level"
    id = Column(UUID(as_uuid=True), primary_key=True, index=True, default=uuid.uuid4())
    player_id = orm.mapped_column(ForeignKey("player.id"), primary_key=True)
    level_id = orm.mapped_column(ForeignKey("level.id"), primary_key=True)    
    
    player: orm.Mapped["Player"] = orm.relationship(back_populates="level_associations")    
    level: orm.Mapped["Level"] = orm.relationship(back_populates="player_associations")
    
    completed = Column(Date)
    is_completed = Column(Boolean, default=True, nullable=False)
    score: orm.Mapped[int] = Column(Integer, default=0)

    def create(self, db):        
        db.add(self)

        if self.is_completed == True:
            self.added_prize_to_player(db)
        
        db.commit()
        return str(self.id)
    
    def added_prize_to_player(self, db):
        level_prizes = db.query(LevelPrize).filter(LevelPrize.level_id==self.level.id)
        players_prizes = []
        for prize in level_prizes:                
            players_prizes.append(PlayerPrize(player=self.player, prize=prize.prize))                                    
        db.add_all(players_prizes)


class Prize(Base): 
    __tablename__ = "prize"
    id: orm.Mapped[int] = orm.mapped_column(Integer, primary_key=True)
    title:orm.Mapped[str] = orm.mapped_column(String(100), index=True, unique=True)

    players: orm.Mapped[List["Player"]] = orm.relationship(
        secondary="player_prize", back_populates="prizes"
    )

    player_associations: orm.Mapped[List["PlayerPrize"]] = orm.relationship(
        back_populates="prize"
    )

    levels: orm.Mapped[List["Level"]] = orm.relationship(
        secondary="level_prize", back_populates="prizes"
    )
    
    level_associations: orm.Mapped[List["LevelPrize"]] = orm.relationship(
        back_populates="prize"
    )

    def create(self, db):
        db.add(self)
        db.commit()
        return self.id


