from fastapi import APIRouter, Depends, status, HTTPException
from fastapi_jwt_auth2 import AuthJWT
from sqlalchemy.orm import Session
from models import User, Product, Order
from schemas import OrderModel, OrderStatusModel
from database import get_db  
from fastapi.encoders import jsonable_encoder

order_router = APIRouter(
    prefix="/order",
)

@order_router.get("/")
async def welcome_page(Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Enter valid access token')
    return {"message": "Bu order route sahifasi"}

@order_router.post("/make", status_code=status.HTTP_201_CREATED)
async def make_order(order: OrderModel, db: Session = Depends(get_db), Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Enter valid access token')
    
    current_user = Authorize.get_jwt_subject()
    user = db.query(User).filter(User.username == current_user).first()
    product = db.query(Product).filter(Product.id == order.product_id).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    new_order = Order(
        quantity=order.quantity,
        product_id=order.product_id,
        user_id=user.id
    )

    db.add(new_order)
    db.commit()
    db.refresh(new_order) 
    data = {
        'success': True,
        'code': 201,
        'message': 'Order created successfully',
        'data': {
            'id': new_order.id,
            'product': {
                'id': product.id,
                'name': product.name,
                'price': product.price,
            },
            'quantity': new_order.quantity,
            'order_statuses': new_order.order_statuses.value if hasattr(new_order.order_statuses, 'value') else new_order.order_statuses,
            'total_price': new_order.quantity * product.price
        }
    }
    return jsonable_encoder(data)

@order_router.get("/list/", status_code=status.HTTP_200_OK)
async def list_all_orders(db: Session = Depends(get_db), Authorize: AuthJWT = Depends()):
    Authorize.jwt_required()
    current_user = Authorize.get_jwt_subject()
    user = db.query(User).filter(User.username == current_user).first()
    
    if user.is_staff:
        orders = db.query(Order).all()
        return jsonable_encoder(orders) 
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only staff can view all orders")

@order_router.get('/{id}/', status_code=status.HTTP_200_OK)
async def get_order_by_id(id: int, db: Session = Depends(get_db), Authorize: AuthJWT = Depends()):
    Authorize.jwt_required()
    user_name = Authorize.get_jwt_subject()
    current_user = db.query(User).filter(User.username == user_name).first()

    if not current_user.is_staff:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    order = db.query(Order).filter(Order.id == id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Order not found')
    
    return jsonable_encoder(order)

@order_router.delete('/{id}/delete/', status_code=status.HTTP_200_OK) 
async def delete_order(id: int, db: Session = Depends(get_db), Authorize: AuthJWT = Depends()):
    Authorize.jwt_required()
    username = Authorize.get_jwt_subject()
    user = db.query(User).filter(User.username == username).first()
    
    order = db.query(Order).filter(Order.id == id).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    if order.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can't delete someone else's order")
    status_val = order.order_statuses.value if hasattr(order.order_statuses, 'value') else order.order_statuses
    if status_val != "PENDING":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only PENDING orders can be deleted")
    
    db.delete(order)
    db.commit()
    return {"success": True, "message": "Order deleted successfully"}