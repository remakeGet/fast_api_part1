from fastapi import FastAPI, HTTPException
from sqlalchemy import select, and_
from sqlalchemy.exc import IntegrityError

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


@app.post("/advertisement", response_model=schema.CreateAdvertisementResponse)
async def create_advertisement(
    advertisement: schema.CreateAdvertisementRequest,
    session: SessionDependency
):
    """Создание нового объявления"""
    advertisement_dict = advertisement.model_dump()
    advertisement_orm = models.Advertisement(**advertisement_dict)
    try:
        await crud.add_item(session, advertisement_orm)
    except IntegrityError as e:
        raise HTTPException(status_code=400, detail="Ошибка при создании объявления")
    return advertisement_orm.id_dict


@app.get("/advertisement/{advertisement_id}", response_model=schema.GetAdvertisementResponse)
async def get_advertisement(
    advertisement_id: int,
    session: SessionDependency
):
    """Получение объявления по ID"""
    advertisement_orm = await crud.get_item_by_id(
        session, models.Advertisement, advertisement_id
    )
    return advertisement_orm.dict


@app.get("/advertisement", response_model=schema.SearchAdvertisementsResponse)
async def search_advertisements(
    session: SessionDependency,
    title: str = None,
    description: str = None,
    author: str = None,
    min_price: float = None,
    max_price: float = None,
    limit: int = 100,
    offset: int = 0
):
    """Поиск объявлений по параметрам"""
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(
            status_code=400, 
            detail="Минимальная цена не может быть больше максимальной"
        )
    
    query = select(models.Advertisement)
    
    conditions = []
    
    if title:
        conditions.append(models.Advertisement.title.ilike(f"%{title}%"))
    if description:
        conditions.append(models.Advertisement.description.ilike(f"%{description}%"))
    if author:
        conditions.append(models.Advertisement.author.ilike(f"%{author}%"))
    if min_price is not None:
        conditions.append(models.Advertisement.price >= min_price)
    if max_price is not None:
        conditions.append(models.Advertisement.price <= max_price)
    
    if conditions:
        query = query.where(and_(*conditions))
    
    query = query.order_by(models.Advertisement.created_at.desc()).limit(limit).offset(offset)
    
    advertisements = await session.scalars(query)
    return {"results": [ad.dict for ad in advertisements]}


@app.patch("/advertisement/{advertisement_id}", response_model=schema.UpdateAdvertisementResponse)
async def update_advertisement(
    advertisement_id: int,
    advertisement_data: schema.UpdateAdvertisementRequest,
    session: SessionDependency
):
    """Обновление объявления"""
    advertisement_dict = advertisement_data.model_dump(exclude_unset=True)
    
    if not advertisement_dict:
        raise HTTPException(status_code=400, detail="Нет данных для обновления")
    
    advertisement_orm = await crud.get_item_by_id(
        session, models.Advertisement, advertisement_id
    )
    
    for field, value in advertisement_dict.items():
        setattr(advertisement_orm, field, value)
    
    try:
        await crud.add_item(session, advertisement_orm)
    except IntegrityError as e:
        raise HTTPException(status_code=400, detail="Ошибка при обновлении объявления")
    
    return SUCCESS_RESPONSE


@app.delete("/advertisement/{advertisement_id}", response_model=schema.DeleteAdvertisementResponse)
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


@app.get("/health")
async def health_check():
    """Проверка работоспособности API"""
    return {"status": "ok"}