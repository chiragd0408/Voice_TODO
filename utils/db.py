from sqlalchemy import create_engine, Column, Integer, String, Date, TIMESTAMP, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import date

DB_USER = "postgres"           
DB_PASSWORD = "Password"   
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "ToDo"            

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True, index=True)
    task_text = Column(String, nullable=False)
    task_date = Column(Date, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

def init_db():
    Base.metadata.create_all(bind=engine)

# Add task
def add_task(task_text: str, task_date=None):
    session = SessionLocal()
    task = Task(task_text=task_text, task_date=task_date)
    session.add(task)
    session.commit()
    session.close()

def get_all_tasks():
    session = SessionLocal()
    tasks = session.query(Task).all()
    session.close()
    return tasks

def get_tasks_by_date(task_date):
    session = SessionLocal()
    tasks = session.query(Task).filter(Task.task_date == task_date).all()
    session.close()
    return [t.task_text for t in tasks]
