from fastapi import FastAPI
from auth_routes import auth_router
from order_routes import order_router
from product_routes import product_router
from fastapi_jwt_auth2 import AuthJWT
from schemas import Settings
from database import engine, Base 

app = FastAPI()

Base.metadata.create_all(bind=engine)

@AuthJWT.load_config
def get_config():
    return Settings()

app.include_router(auth_router)
app.include_router(order_router)
app.include_router(product_router)

@app.get("/")
async def root():
    return {
        "message": "Delivery Service API-ga xush kelibsiz!",
        "docs": "/docs" 
    }