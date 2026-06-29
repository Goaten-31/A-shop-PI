from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.declarative import declarative_base

from pydantic import BaseModel
from typing import Optional, List, ClassVar

from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI()

user = os.getenv("DB_USER")
password = os.getenv("DB_PASSWORD")
host = os.getenv("DB_HOST")
port = os.getenv("DB_PORT")
db_name = os.getenv("DB_NAME")

db_url = f"postgresql://{user}:{password}@{host}:{port}/{db_name}"
engine = create_engine(db_url)
SessionLocale = sessionmaker(autocommit=False,autoflush=False, bind=engine)
Base = declarative_base()

class ProductDB(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(128), nullable=False, unique=True)
    description = Column(String(256), nullable=False)
    quantity = Column(Integer,nullable=False)

class ProductCreate(BaseModel):
    name: str
    description: str
    quantity: int

class ProductResponse(BaseModel):
    id: int
    name: str
    description: str
    quantity: int

    class Config:
        from_attributes = True

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocale()
    try:
        yield db
    finally:
        db.close()

get_db()

@app.get("/")
def root():
    raise HTTPException( 200,detail="Working Gateway, HTTP Response Code: 200")

@app.get("/products/{id}", response_model=ProductResponse)
def get_product(id: int, db: Session = Depends(get_db)):
    product = db.query(ProductDB).filter(ProductDB.id == id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product Not Found")
    return product

@app.post("/products/add-to-table", response_model=ProductResponse)
def add_product(productdb: ProductCreate, db: Session = Depends(get_db)):
    if db.query(ProductDB).filter(ProductDB.name == productdb.name).first():
        raise HTTPException(status_code=400, detail="Product Already Exists")

    productdb = ProductDB(
        name=productdb.name,
        description=productdb.description,
        quantity=productdb.quantity
    )

    db.add(productdb)
    db.commit()
    db.refresh(productdb)
    return productdb