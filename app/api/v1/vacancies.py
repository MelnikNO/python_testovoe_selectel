from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.vacancy import (
    create_vacancy,
    delete_vacancy,
    get_vacancy,
    get_vacancy_by_external_id,
    list_vacancies,
    update_vacancy,
)
from app.db.session import async_session_maker
from app.schemas.vacancy import VacancyCreate, VacancyRead, VacancyUpdate

router = APIRouter(prefix="/vacancies", tags=["vacancies"])


async def get_session() -> AsyncSession:
    async with async_session_maker() as session:
        yield session


@router.get("/", response_model=List[VacancyRead])
async def list_vacancies_endpoint(
    timetable_mode_name: Optional[str] = Query(None, description="Фильтр по типу занятости"),
    city_name: Optional[str] = Query(None, description="Фильтр по городу"),  
    tag_name: Optional[str] = Query(None, description="Фильтр по тегу"),  
    is_hot: Optional[bool] = Query(None, description="Фильтр по горячим вакансиям"),  
    skip: int = Query(0, ge=0, description="Пропустить записей"),  
    limit: int = Query(100, ge=1, le=1000, description="Лимит записей"),  
    session: AsyncSession = Depends(get_session),
) -> List[VacancyRead]:
    return await list_vacancies(
        session, 
        timetable_mode_name=timetable_mode_name,
        city_name=city_name, 
        tag_name=tag_name,  
        is_hot=is_hot,  
        skip=skip,  
        limit=limit  
    )

@router.get("/{vacancy_id}", response_model=VacancyRead)
async def get_vacancy_endpoint(
    vacancy_id: int, session: AsyncSession = Depends(get_session)
) -> VacancyRead:
    vacancy = await get_vacancy(session, vacancy_id)
    if not vacancy:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    return vacancy


@router.post("/", response_model=VacancyRead, status_code=status.HTTP_201_CREATED)
async def create_vacancy_endpoint(
    payload: VacancyCreate, session: AsyncSession = Depends(get_session)
) -> VacancyRead:
    if payload.external_id is not None:
        existing = await get_vacancy_by_external_id(session, payload.external_id)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Vacancy with external_id {payload.external_id} already exists"
                )
    return await create_vacancy(session, payload)


@router.put("/{vacancy_id}", response_model=VacancyRead)
async def update_vacancy_endpoint(
    vacancy_id: int,
    payload: VacancyUpdate,
    session: AsyncSession = Depends(get_session),
) -> VacancyRead:
    vacancy = await get_vacancy(session, vacancy_id)
    if not vacancy:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    return await update_vacancy(session, vacancy, payload)


@router.delete("/{vacancy_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_vacancy_endpoint(
    vacancy_id: int, session: AsyncSession = Depends(get_session)
) -> None:
    vacancy = await get_vacancy(session, vacancy_id)
    if not vacancy:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    await delete_vacancy(session, vacancy)
