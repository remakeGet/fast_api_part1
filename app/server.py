from fastapi import FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.sql import or_

import crud
import models
import schema
from dependency import SessionDependency  
from lifespan import lifespan
from constants import SUCCESS_RESPONSE

app = FastAPI(
    title="Advertisement API",
    description="API для сервиса объявлений купли/продажи",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)


@app.post("/api/v1/advertisement", response_model=schema.CreateAdvertisementResponse)
async def create_advertisement(
    advertisement: schema.CreateAdvertisementRequest,
    session: SessionDependency
):
    """Создание нового объявления"""
    advertisement_dict = advertisement.model_dump(exclude_unset=True)
    advertisement_orm = models.Advertisement(**advertisement_dict)
    await crud.add_item(session, advertisement_orm)
    return advertisement_orm.id_dict


@app.get("/api/v1/advertisement/{advertisement_id}", response_model=schema.GetAdvertisementResponse)
async def get_advertisement(
    advertisement_id: int,
    session: SessionDependency
):
    """Получение объявления по ID"""
    advertisement_orm = await crud.get_item_by_id(
        session, models.Advertisement, advertisement_id
    )
    return advertisement_orm.dict


@app.get("/api/v1/advertisement", response_model=schema.SearchAdvertisementsResponse)
async def search_advertisements(
    session: SessionDependency,
    title: str = None,
    author: str = None,
    min_price: float = None,
    max_price: float = None
):
    """Поиск объявлений по параметрам"""
    query = select(models.Advertisement)
    
    conditions = []
    
    if title:
        conditions.append(models.Advertisement.title.ilike(f"%{title}%"))
    if author:
        conditions.append(models.Advertisement.author.ilike(f"%{author}%"))
    if min_price is not None:
        conditions.append(models.Advertisement.price >= min_price)
    if max_price is not None:
        conditions.append(models.Advertisement.price <= max_price)
    
    if conditions:
        query = query.where(or_(*conditions))
    
    query = query.order_by(models.Advertisement.created_at.desc()).limit(100)
    
    advertisements = await session.scalars(query)
    return {"results": [ad.dict for ad in advertisements]}


@app.patch("/api/v1/advertisement/{advertisement_id}", response_model=schema.UpdateAdvertisementResponse)
async def update_advertisement(
    advertisement_id: int,
    advertisement_data: schema.UpdateAdvertisementRequest,
    session: SessionDependency
):
    """Обновление объявления"""
    advertisement_dict = advertisement_data.model_dump(exclude_unset=True)
    
    if not advertisement_dict:
        raise HTTPException(400, "No data provided for update")
    
    advertisement_orm = await crud.get_item_by_id(
        session, models.Advertisement, advertisement_id
    )
    
    for field, value in advertisement_dict.items():
        setattr(advertisement_orm, field, value)
    
    await crud.add_item(session, advertisement_orm)
    return SUCCESS_RESPONSE


@app.delete("/api/v1/advertisement/{advertisement_id}", response_model=schema.DeleteAdvertisementResponse)
async def delete_advertisement(
    advertisement_id: int,
    session: SessionDependency
):
    """Удаление объявления"""
    advertisement_orm = await crud.get_item_by_id(
        session, models.Advertisement, advertisement_id
    )
    await crud.delete_item(session, advertisement_orm)
    return SUCCESS_RESPONSE


@app.get("/api/v1/health")
async def health_check():
    """Проверка работоспособности API"""
    return {"status": "ok"}