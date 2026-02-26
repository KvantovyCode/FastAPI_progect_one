from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from database import engine, SessionLocal
from models import Base, Advertisement
from schemas import AdvertisementCreate, AdvertisementUpdate, AdvertisementResponse

Base.metadata.create_all(bind=engine)

app = FastAPI()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/advertisement", response_model=AdvertisementResponse)
def create_ad(ad: AdvertisementCreate, db: Session = Depends(get_db)):
    new_ad = Advertisement(**ad.dict())
    db.add(new_ad)
    db.commit()
    db.refresh(new_ad)
    return new_ad


@app.get("/advertisement/{ad_id}", response_model=AdvertisementResponse)
def get_ad(ad_id: int, db: Session = Depends(get_db)):
    ad = db.query(Advertisement).get(ad_id)
    if not ad:
        raise HTTPException(status_code=404, detail="Not found")
    return ad


@app.patch("/advertisement/{ad_id}", response_model=AdvertisementResponse)
def update_ad(ad_id: int, ad_data: AdvertisementUpdate, db: Session = Depends(get_db)):
    ad = db.query(Advertisement).get(ad_id)
    if not ad:
        raise HTTPException(status_code=404, detail="Not found")

    for field, value in ad_data.dict(exclude_unset=True).items():
        setattr(ad, field, value)

    db.commit()
    db.refresh(ad)
    return ad


@app.delete("/advertisement/{ad_id}")
def delete_ad(ad_id: int, db: Session = Depends(get_db)):
    ad = db.query(Advertisement).get(ad_id)
    if not ad:
        raise HTTPException(status_code=404, detail="Not found")

    db.delete(ad)
    db.commit()
    return {"status": "deleted"}


@app.get("/advertisement")
def search_ads(query_string: str = "", db: Session = Depends(get_db)):
    ads = db.query(Advertisement).filter(
        Advertisement.title.contains(query_string)
    ).all()
    return ads

