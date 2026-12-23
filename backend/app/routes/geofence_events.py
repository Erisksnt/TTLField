from fastapi import APIRouter, Query, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select
from datetime import datetime
from typing import Literal, Optional

from app.database import get_db
from app.models.geofence_event import GeofenceEvent
from app.models.user import User
from app.utils.dependencies import require_roles

router = APIRouter(
    prefix="/geofence-events",
    tags=["Geofence Events"]
)

@router.get("/")
async def get_geofence_events(
    device_id: Optional[int] = Query(None, description="Filtrar por ID do dispositivo (Traccar)"),
    geofence_id: Optional[str] = Query(None, description="Filtrar por ID da geofence (UUID)"),
    event_type: Optional[Literal["enter", "exit"]] = Query(
        None,
        description="Filtrar por tipo: 'enter' ou 'exit'",
    ),
    from_date: Optional[datetime] = Query(None, description="Data/hora inicial (ISO 8601)"),
    to_date: Optional[datetime] = Query(None, description="Data/hora final (ISO 8601)"),
    limit: int = Query(100, ge=1, le=500, description="Limite de registros retornados"),
    offset: int = Query(0, ge=0, description="Páginação - deslocamento"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "viewer")),
):
    """
    Retorna eventos de entrada/saída de geofences.
    """
    conditions = []
    if device_id is not None:
        conditions.append(GeofenceEvent.device_id == device_id)
    if geofence_id is not None:
        conditions.append(GeofenceEvent.geofence_id == geofence_id)
    if event_type is not None:
        conditions.append(GeofenceEvent.event_type == event_type)
    if from_date is not None:
        conditions.append(GeofenceEvent.timestamp >= from_date)
    if to_date is not None:
        conditions.append(GeofenceEvent.timestamp <= to_date)

    count_stmt = select(func.count()).select_from(GeofenceEvent)
    if conditions:
        count_stmt = count_stmt.where(*conditions)
    total = (await db.execute(count_stmt)).scalar_one()

    stmt = select(GeofenceEvent)
    if conditions:
        stmt = stmt.where(*conditions)
    stmt = stmt.order_by(GeofenceEvent.timestamp.desc()).offset(offset).limit(limit)
    events = (await db.execute(stmt)).scalars().all()

    return {
        "total": total,
        "offset": offset,
        "limit": limit,
        "events": [
            {
                "id": event.id,
                "device_id": event.device_id,
                "geofence_id": event.geofence_id,
                "event_type": event.event_type,
                "timestamp": event.timestamp,
                "latitude": event.latitude,
                "longitude": event.longitude,
                "duration_seconds": event.duration_seconds,
            }
            for event in events
        ],
    }


@router.get("/current-state/{device_id}")
async def get_current_geofence_state(
    device_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "viewer")),
):
    """
    Retorna a última geofence em que o dispositivo está (entrada sem saída).
    Útil para saber onde o dispositivo está atualmente.
    """
    # Buscar o último evento de entrada para este dispositivo
    enter_stmt = (
        select(GeofenceEvent)
        .where(
            GeofenceEvent.device_id == device_id,
            GeofenceEvent.event_type == "enter",
        )
        .order_by(GeofenceEvent.timestamp.desc())
        .limit(1)
    )
    last_enter = (await db.execute(enter_stmt)).scalar_one_or_none()

    if not last_enter:
        return {"device_id": device_id, "geofence_id": None, "inside": False}

    # Verificar se há uma saída posterior a essa entrada
    exit_stmt = (
        select(GeofenceEvent)
        .where(
            GeofenceEvent.device_id == device_id,
            GeofenceEvent.event_type == "exit",
            GeofenceEvent.timestamp > last_enter.timestamp,
        )
        .order_by(GeofenceEvent.timestamp.desc())
        .limit(1)
    )
    last_exit = (await db.execute(exit_stmt)).scalar_one_or_none()

    if last_exit:
        # Sair depois da entrada -> não está mais dentro
        return {"device_id": device_id, "geofence_id": None, "inside": False}
    else:
        # Ainda está dentro da geofence da última entrada
        return {
            "device_id": device_id,
            "geofence_id": last_enter.geofence_id,
            "inside": True,
            "since": last_enter.timestamp
        }