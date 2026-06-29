from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.declarative import declarative_base

from pydantic import BaseModel
from typing import Optional, List

from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI()

@app.get("/")
def root():
    raise HTTPException( 200,detail="Working Gateway, HTTP Response Code: 200")

@app.post("/table")
def table():
    return