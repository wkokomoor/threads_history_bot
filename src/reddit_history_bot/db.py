from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
import os
from datetime import datetime

DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql+psycopg2://user:password@localhost:5432/reddit_history_bot")

engine = create_engine(DATABASE_URL, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


class CommentLog(Base):
    __tablename__ = "comment_logs"
    id = Column(Integer, primary_key=True, index=True)
    account = Column(String(128), nullable=False)
    reddit_id = Column(String(64), nullable=False, unique=True)
    body = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    # status: 'preview' | 'posted' | 'failed'
    status = Column(String(32), nullable=False, default="preview")


def init_db():
    Base.metadata.create_all(bind=engine)
