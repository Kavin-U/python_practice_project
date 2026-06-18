from sqlalchemy import create_engine;
from sqlalchemy.orm import sessionmaker, declarative_base;
from dotenv import load_dotenv;
import os

load_dotenv()

Database_url = os.getenv("DATABASE_URL")

pyengine = create_engine(Database_url)

db_session = sessionmaker(bind=pyengine, autoflush=False)

Base = declarative_base()