from datetime import datetime
from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

class pointService:
  def get_point(self,db: Session) -> dict:
    return {
      "data":1,
    }