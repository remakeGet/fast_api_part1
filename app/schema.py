from typing import Literal, Optional
import datetime

from pydantic import BaseModel, Field, validator


class IdResponse(BaseModel):
    id: int


class SuccessResponse(BaseModel):
    status: Literal["success"]


class CreateAdvertisementRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=1)
    price: float = Field(..., gt=0)
    author: str = Field(..., min_length=1, max_length=100)


class CreateAdvertisementResponse(IdResponse):
    pass


class UpdateAdvertisementRequest(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, min_length=1)
    price: Optional[float] = Field(None, gt=0)
    author: Optional[str] = Field(None, min_length=1, max_length=100)


class UpdateAdvertisementResponse(SuccessResponse):
    pass


class GetAdvertisementResponse(BaseModel):
    id: int
    title: str
    description: str
    price: float
    author: str
    created_at: datetime.datetime


class SearchAdvertisementsResponse(BaseModel):
    results: list[GetAdvertisementResponse]


class DeleteAdvertisementResponse(SuccessResponse):
    pass