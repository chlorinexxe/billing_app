from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base

engine = create_engine("sqlite:///billing.db", echo=False)
Session = sessionmaker(bind=engine)
session = Session()

# Create tables if they don’t exist
Base.metadata.create_all(engine)
