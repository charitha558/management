"""Material Management CRUD, low-stock alerts, and transaction tracking."""

from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.entities import Material, MaterialTransaction, User
from app.schemas.schemas import MaterialCreate, MaterialResponse, MaterialUpdate
from app.utils.security import get_optional_user

router = APIRouter(prefix="/materials", tags=["Materials"])


def _serialize_material(m: Material) -> dict:
    return {
        "id": m.id,
        "project_id": m.project_id,
        "name": m.name,
        "category": m.category,
        "unit": m.unit,
        "available_quantity": m.available_quantity,
        "used_quantity": m.used_quantity,
        "reorder_level": m.reorder_level,
        "unit_price": m.unit_price,
        "supplier": m.supplier,
        "last_restocked": m.last_restocked,
        "is_low_stock": m.available_quantity <= m.reorder_level,
        "inventory_value": round(m.available_quantity * m.unit_price, 2),
        "updated_at": m.updated_at,
    }


@router.get("", response_model=List[MaterialResponse])
def list_materials(
    category: Optional[str] = Query(default=None),
    low_stock_only: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    q = db.query(Material)
    if category and category != "All":
        q = q.filter(Material.category == category)
    items = q.order_by(Material.category.asc(), Material.name.asc()).all()
    if low_stock_only:
        items = [m for m in items if m.available_quantity <= m.reorder_level]
    return [_serialize_material(m) for m in items]


@router.post("", response_model=MaterialResponse, status_code=status.HTTP_201_CREATED)
def create_material(
    payload: MaterialCreate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    mat = Material(
        **payload.model_dump(exclude={"last_restocked"}),
        last_restocked=payload.last_restocked or date.today(),
    )
    db.add(mat)
    db.flush()

    tx = MaterialTransaction(
        material_id=mat.id,
        project_id=mat.project_id,
        transaction_type="IN",
        quantity=mat.available_quantity,
        unit_cost=mat.unit_price,
        total_cost=round(mat.available_quantity * mat.unit_price, 2),
        reference_note="Initial stock added",
        performed_by=current_user.id if current_user else None,
    )
    db.add(tx)
    db.commit()
    db.refresh(mat)
    return _serialize_material(mat)


@router.put("/{material_id}", response_model=MaterialResponse)
def update_material(
    material_id: int,
    payload: MaterialUpdate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    mat = db.query(Material).filter(Material.id == material_id).first()
    if not mat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Material not found.")

    old_qty = mat.available_quantity
    updates = payload.model_dump(exclude_unset=True, exclude={"transaction_note"})
    for key, val in updates.items():
        setattr(mat, key, val)

    new_qty = mat.available_quantity
    if new_qty != old_qty:
        diff = new_qty - old_qty
        tx_type = "IN" if diff > 0 else "OUT"
        if diff > 0:
            mat.last_restocked = date.today()
        db.add(
            MaterialTransaction(
                material_id=mat.id,
                project_id=mat.project_id,
                transaction_type=tx_type,
                quantity=abs(diff),
                unit_cost=mat.unit_price,
                total_cost=round(abs(diff) * mat.unit_price, 2),
                reference_note=payload.transaction_note or f"Stock updated ({old_qty:g} → {new_qty:g})",
                performed_by=current_user.id if current_user else None,
            )
        )

    db.commit()
    db.refresh(mat)
    return _serialize_material(mat)


@router.delete("/{material_id}", status_code=status.HTTP_200_OK)
def delete_material(material_id: int, db: Session = Depends(get_db)):
    mat = db.query(Material).filter(Material.id == material_id).first()
    if not mat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Material not found.")
    name = mat.name
    db.delete(mat)
    db.commit()
    return {"message": f"Material '{name}' deleted.", "id": material_id}


@router.get("/transactions")
def list_transactions(db: Session = Depends(get_db)):
    txs = db.query(MaterialTransaction).order_by(MaterialTransaction.transaction_date.desc()).limit(30).all()
    return [
        {
            "id": t.id,
            "material_id": t.material_id,
            "material_name": t.material.name if t.material else "-",
            "transaction_type": t.transaction_type,
            "quantity": t.quantity,
            "unit_cost": t.unit_cost,
            "total_cost": t.total_cost,
            "reference_note": t.reference_note,
            "transaction_date": t.transaction_date.isoformat(),
        }
        for t in txs
    ]
