"""
Phân tích Input/Output:

- Input: Client gửi request POST /inventories với body JSON gồm:
{
    "warehouse_code": "WH-HN-01",
    "location": "Hà Nội"
}
- Output:
- Nếu warehouse_code chưa tồn tại: trả về thông tin phiếu kho vận vừa tạo, kèm status code 201 Created.
- Nếu warehouse_code đã tồn tại: trả về lỗi 400 Bad Request với thông báo "Mã kho vận đã tồn tại trên hệ thống, không thể tạo trùng".

Thuật toán tuần tự:

1. Nhận dữ liệu từ client (warehouse_code, location).
2. Mở session kết nối MySQL.
3. Thực hiện SELECT:
existing = db.query(InventoryModel).filter(InventoryModel.warehouse_code == warehouse_code).first()
4. Nếu existing khác None:
- raise HTTPException(status_code=400, detail="Mã kho vận đã tồn tại trên hệ thống, không thể tạo trùng")
5. Nếu chưa tồn tại:
- Tạo đối tượng InventoryModel mới.
- db.add(new_inventory)
- db.commit()
- db.refresh(new_inventory)
- Trả về new_inventory với status code 201
6. Đóng session trong khối finally để giải phóng kết nối.
"""

from fastapi import FastAPI, HTTPException, status, Depends
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session

DATABASE_URL = "mysql+pymysql://root:12345678@localhost:3306/ecommerce_db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class InventoryModel(Base):
    __tablename__ = "inventories"
    id = Column(Integer, primary_key=True)
    warehouse_code = Column(String(50), unique=True, nullable=False)
    location = Column(String(100), nullable=False)

class InventoryCreate(BaseModel):
    warehouse_code: str
    location: str




def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
app = FastAPI()

@app.post("/inventories", status_code=status.HTTP_201_CREATED)
def create_inventory(inventory: InventoryCreate, db: Session = Depends(get_db)):
    existing = db.query(InventoryModel).filter(InventoryModel.warehouse_code == inventory.warehouse_code).first()
    if existing:
        raise HTTPException(status_code=400, detail="Mã kho vận đã tồn tại trên hệ thống, không thể tạo trùng")
    new_inventory = InventoryModel(
        warehouse_code=inventory.warehouse_code,
        location=inventory.location
    )
    db.add(new_inventory)
    db.commit()
    db.refresh(new_inventory)
    return {
        "message": "qưeqweweqweqwe",
        "data":new_inventory
    }

