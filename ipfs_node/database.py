import os

from sqlalchemy import create_engine, Column, String, LargeBinary, JSON
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://ipfs:ipfs_password@127.0.0.1:5433/ipfs"
)

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False
)

Base = declarative_base()


class Block(Base):
    __tablename__ = "blocks"

    cid = Column(String, primary_key=True)
    data = Column(LargeBinary, nullable=False)


class Manifest(Base):
    __tablename__ = "manifests"

    cid = Column(String, primary_key=True)
    chunks = Column(JSON, nullable=False)


def init_db():
    Base.metadata.create_all(bind=engine)
