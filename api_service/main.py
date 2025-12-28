"""FastAPI приложение для маскирования данных."""

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any

from data_masking_core import (
    PhoneNumberMasker,
    EmailMasker,
    NameMasker,
    PhoneMaskingStrategy,
    EmailMaskingStrategy,
    NameMaskingStrategy,
)
from cryptography.fernet import Fernet

app = FastAPI(
    title="Data Masking API",
    description="API для обезличивания персональных данных",
    version="0.1.0"
)


class MaskRequest(BaseModel):
    """Запрос на маскирование данных."""
    data: str = Field(..., description="Данные для маскирования")
    data_type: str = Field(..., description="Тип данных: phone, email, name")
    strategy: str = Field(..., description="Стратегия маскирования")
    key: Optional[str] = Field(None, description="Ключ шифрования (для REVERSIBLE)")


class UnmaskRequest(BaseModel):
    """Запрос на размаскирование данных."""
    masked_data: str = Field(..., description="Замаскированные данные")
    data_type: str = Field(..., description="Тип данных: phone, email, name")
    strategy: str = Field(..., description="Стратегия маскирования")
    key: Optional[str] = Field(None, description="Ключ шифрования (для REVERSIBLE)")


class MaskResponse(BaseModel):
    """Ответ с замаскированными данными."""
    masked_data: str
    original_data: str


class UnmaskResponse(BaseModel):
    """Ответ с восстановленными данными."""
    original_data: str
    masked_data: str


class DatabaseMaskRequest(BaseModel):
    """Запрос на маскирование данных из БД."""
    table: str = Field(..., description="Название таблицы")
    columns: Dict[str, Dict[str, str]] = Field(..., description="Конфигурация маскирования столбцов")


@app.get("/health")
async def health_check():
    """Проверка здоровья сервиса."""
    return {"status": "ok", "service": "data-masking-api"}


@app.post("/api/v1/mask", response_model=MaskResponse)
async def mask_data(request: MaskRequest):
    """
    Маскирует данные согласно указанной стратегии.
    
    Args:
        request: Запрос с данными для маскирования
        
    Returns:
        MaskResponse: Замаскированные данные
    """
    try:
        # Определяем маскировщик в зависимости от типа данных
        if request.data_type == "phone":
            strategy = PhoneMaskingStrategy[request.strategy.upper()]
            masker = PhoneNumberMasker(strategy=strategy)
        elif request.data_type == "email":
            strategy = EmailMaskingStrategy[request.strategy.upper()]
            key = None
            if request.key:
                key = request.key.encode() if isinstance(request.key, str) else request.key
            masker = EmailMasker(strategy=strategy, key=key)
        elif request.data_type == "name":
            strategy = NameMaskingStrategy[request.strategy.upper()]
            key = None
            if request.key:
                key = request.key.encode() if isinstance(request.key, str) else request.key
            masker = NameMasker(strategy=strategy, key=key)
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Неизвестный тип данных: {request.data_type}"
            )
        
        masked = masker.mask(request.data)
        
        return MaskResponse(
            masked_data=masked,
            original_data=request.data
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except KeyError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Неизвестная стратегия: {request.strategy}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/unmask", response_model=UnmaskResponse)
async def unmask_data(request: UnmaskRequest):
    """
    Восстанавливает оригинальные данные из замаскированных.
    
    Args:
        request: Запрос с замаскированными данными
        
    Returns:
        UnmaskResponse: Восстановленные данные
    """
    try:
        # Определяем маскировщик в зависимости от типа данных
        if request.data_type == "phone":
            strategy = PhoneMaskingStrategy[request.strategy.upper()]
            masker = PhoneNumberMasker(strategy=strategy)
        elif request.data_type == "email":
            strategy = EmailMaskingStrategy[request.strategy.upper()]
            key = None
            if request.key:
                key = request.key.encode() if isinstance(request.key, str) else request.key
            masker = EmailMasker(strategy=strategy, key=key)
        elif request.data_type == "name":
            strategy = NameMaskingStrategy[request.strategy.upper()]
            key = None
            if request.key:
                key = request.key.encode() if isinstance(request.key, str) else request.key
            masker = NameMasker(strategy=strategy, key=key)
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Неизвестный тип данных: {request.data_type}"
            )
        
        original = masker.unmask(request.masked_data)
        
        return UnmaskResponse(
            original_data=original,
            masked_data=request.masked_data
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except KeyError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Неизвестная стратегия: {request.strategy}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

