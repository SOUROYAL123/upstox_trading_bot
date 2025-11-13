from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from datetime import datetime

Base = declarative_base()

class Trade(Base):
    __tablename__ = 'trades'
    
    id = Column(Integer, primary_key=True)
    symbol = Column(String, nullable=False)
    action = Column(String, nullable=False)
    quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

class Database:
    def __init__(self):
        self.engine = create_engine(os.getenv('DATABASE_URL', 'sqlite:///trading_bot.db'))
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    def save_trade(self, symbol, action, quantity, price):
        session = self.Session()
        trade = Trade(symbol=symbol, action=action, quantity=quantity, price=price)
        session.add(trade)
        session.commit()
        session.close()

    def get_all_trades(self):
        session = self.Session()
        trades = session.query(Trade).all()
        session.close()
        return trades

    def get_trade_summary(self):
        session = self.Session()
        summary = session.query(Trade.action, func.count(Trade.id)).group_by(Trade.action).all()
        session.close()
        return summary

    def close(self):
        self.engine.dispose()