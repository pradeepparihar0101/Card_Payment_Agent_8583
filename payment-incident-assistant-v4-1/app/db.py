import os
from datetime import datetime,timezone
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine,Column,Integer,String,Float,DateTime,Text
from sqlalchemy.orm import DeclarativeBase,sessionmaker
load_dotenv(Path(__file__).resolve().parents[1]/'.env',override=True)
class Base(DeclarativeBase): pass
class Transaction(Base):
 __tablename__='transactions'
 id=Column(Integer,primary_key=True)
 transaction_id=Column(String(64),unique=True,nullable=False,index=True)
 correlation_id=Column(String(64),nullable=False,index=True)
 event_time=Column(DateTime,nullable=False,index=True)
 issuer=Column(String(64),nullable=False,index=True)
 merchant_id=Column(String(64),nullable=False)
 channel=Column(String(32),nullable=False)
 amount=Column(Float,nullable=False)
 response_code=Column(String(4),nullable=False,index=True)
class AppLog(Base):
 __tablename__='application_logs'
 id=Column(Integer,primary_key=True)
 event_time=Column(DateTime,nullable=False,index=True)
 level=Column(String(16),nullable=False)
 component=Column(String(80),nullable=False)
 correlation_id=Column(String(64),nullable=False,index=True)
 message=Column(Text,nullable=False)
class Incident(Base):
 __tablename__='incidents'
 id=Column(Integer,primary_key=True)
 incident_key=Column(String(128),unique=True,nullable=False)
 issuer=Column(String(64),nullable=False)
 category=Column(String(40),nullable=False)
 count=Column(Integer,nullable=False)
 total=Column(Integer,nullable=False)
 rate=Column(Float,nullable=False)
 severity=Column(String(12),nullable=False)
 evidence=Column(Text,nullable=False)
 status=Column(String(16),nullable=False,default='OPEN')
 created_at=Column(DateTime,default=lambda:datetime.now(timezone.utc).replace(tzinfo=None),nullable=False)
def make_engine(url=None):
 url=url or os.getenv('DATABASE_URL','sqlite:///./payment_v4.db')
 opts={'connect_args':{'check_same_thread':False}} if url.startswith('sqlite') else {}
 return create_engine(url,pool_pre_ping=True,**opts)
def init_db(engine):Base.metadata.create_all(engine)
def get_session(engine):return sessionmaker(bind=engine,expire_on_commit=False)()
