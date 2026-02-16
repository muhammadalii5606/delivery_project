from fastapi import APIRouter, Depends, status, HTTPException
from fastapi.encoders import jsonable_encoder
from fastapi_jwt_auth2 import AuthJWT
from sqlalchemy.orm import Session
from models import User, Product
from schemas import ProductModel
from database import get_db

product_router = APIRouter(
    prefix="/product",
)

@product_router.post("/create", status_code=status.HTTP_201_CREATED)
async def create_product(product: ProductModel, db: Session = Depends(get_db), Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Enter valid access token')
    
    user = Authorize.get_jwt_subject()
    current_user = db.query(User).filter(User.username == user).first()
    
    if current_user and current_user.is_staff:
        new_product = Product(
            name=product.name,
            price=product.price,
        )
        db.add(new_product)
        db.commit()
        db.refresh(new_product)
        
        return {
            'success': True,
            'code': 201,
            'message': 'Product created successfully',
            'data': {
                'id': new_product.id,
                'name': new_product.name,
                'price': new_product.price,
            }
        }
    else:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='You do not have permission to perform this action')

@product_router.get("/list/", status_code=status.HTTP_200_OK)
async def list_all_product(db: Session = Depends(get_db), Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Enter valid access token')
    products = db.query(Product).all()
    return jsonable_encoder(products)

@product_router.get('/{id}/', status_code=status.HTTP_200_OK)
async def get_product_by_id(id: int, db: Session = Depends(get_db), Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Enter valid access token')

    product = db.query(Product).filter(Product.id == id).first()
    if product:
        return jsonable_encoder(product)
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Product not found')

@product_router.delete('/{id}/delete', status_code=status.HTTP_200_OK)
async def delete_product_by_id(id: int, db: Session = Depends(get_db), Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Enter valid access token')

    user = Authorize.get_jwt_subject()
    current_user = db.query(User).filter(User.username == user).first()
    
    if current_user and current_user.is_staff:
        product = db.query(Product).filter(Product.id == id).first()
        if product:
            db.delete(product)
            db.commit()
            return {
                'success': True,
                'message': f"Product with id {id} deleted successfully"
            }
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Product not found')
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only staff can delete products")

@product_router.put('/{id}/update', status_code=status.HTTP_200_OK)
async def update_product_by_id(id: int, update_data: ProductModel, db: Session = Depends(get_db), Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Enter valid access token')

    user = Authorize.get_jwt_subject()
    current_user = db.query(User).filter(User.username == user).first()
    
    if current_user and current_user.is_staff:
        product = db.query(Product).filter(Product.id == id).first()
        if product:
            update_dict = update_data.model_dump(exclude_unset=True)
            for key, value in update_dict.items():
                setattr(product, key, value)
            
            db.commit()
            db.refresh(product)
            return {
                'success': True,
                'message': "Product updated successfully",
                'data': jsonable_encoder(product)
            }
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Product not found')
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only staff can update products")