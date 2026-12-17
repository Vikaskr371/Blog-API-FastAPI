from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "postgresql://postgres:1234@localhost/blogdb"


engine = create_engine(DATABASE_URL)
Sessionlocal = sessionmaker(bind= engine)
Base = declarative_base()