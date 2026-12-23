from datetime import datetime
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.alert import Alert
from app.models.user import User
from app.schemas.alert import AlertAcknowledge, AlertResponse
from app.utils.dependencies import require_roles


router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("", response_model=list[AlertResponse])
async def list_alerts(
    technician_id: Optional[str] = None,
    alert_type: Optional[str] = None,
    severity: Optional[Literal["low", "medium", "high", "critical"]] = None,
    is_active: Optional[bool] = None,
    is_acknowledged: Optional[bool] = None,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "viewer")),
):
    stmt = select(Alert)
    if technician_id is not None:
        stmt = stmt.where(Alert.technician_id == technician_id)
    if alert_type is not None:
        stmt = stmt.where(Alert.alert_type == alert_type)
    if severity is not None:
        stmt = stmt.where(Alert.severity == severity)
    if is_active is not None:
        stmt = stmt.where(Alert.is_active == is_active)
    if is_acknowledged is not None:
        stmt = stmt.where(Alert.is_acknowledged == is_acknowledged)

    stmt = stmt.order_by(Alert.triggered_at.desc()).offset(offset).limit(limit)
    alerts = (await db.execute(stmt)).scalars().all()
    return [AlertResponse.model_validate(alert) for alert in alerts]


@router.post("/{alert_id}/acknowledge", response_model=AlertResponse)
async def acknowledge_alert(
    alert_id: str,
    acknowledgement: AlertAcknowledge,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    result = await db.execute(select(Alert).where(Alert.id == alert_id))
    alert = result.scalar_one_or_none()
    if alert is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alerta não encontrado",
        )

    alert.is_active = False
    alert.is_acknowledged = True
    alert.acknowledged_at = datetime.utcnow()
    alert.acknowledged_by = acknowledgement.acknowledged_by

    await db.commit()
    await db.refresh(alert)
    return AlertResponse.model_validate(alert)
