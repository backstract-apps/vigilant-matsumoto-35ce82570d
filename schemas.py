from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ShopOrderItems(BaseModel):
    shop_order_id: int
    shop_product_id: int
    quantity: int
    unit_price_amount: float
    created_at_dt: Optional[Any]=None


class ReadShopOrderItems(BaseModel):
    shop_order_id: int
    shop_product_id: int
    quantity: int
    unit_price_amount: float
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ShopOrders(BaseModel):
    user_id: int
    total_amount: float
    discount_code: Optional[str]=None
    shipping_address_text: Optional[str]=None
    payment_status: Optional[str]=None
    order_status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadShopOrders(BaseModel):
    user_id: int
    total_amount: float
    discount_code: Optional[str]=None
    shipping_address_text: Optional[str]=None
    payment_status: Optional[str]=None
    order_status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ShopProducts(BaseModel):
    name: str
    description: Optional[str]=None
    category: Optional[str]=None
    price_amount: float
    discount_price_amount: Optional[float]=None
    stock_quantity: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    size_variants: Optional[str]=None
    color_variants: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadShopProducts(BaseModel):
    name: str
    description: Optional[str]=None
    category: Optional[str]=None
    price_amount: float
    discount_price_amount: Optional[float]=None
    stock_quantity: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    size_variants: Optional[str]=None
    color_variants: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ShopPromotions(BaseModel):
    code: str
    discount_percent: int
    expires_at_dt: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadShopPromotions(BaseModel):
    code: str
    discount_percent: int
    expires_at_dt: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ShopWishlists(BaseModel):
    user_id: int
    shop_product_id: int
    created_at_dt: Optional[Any]=None


class ReadShopWishlists(BaseModel):
    user_id: int
    shop_product_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    full_name: Optional[str]=None
    phone_number: Optional[str]=None
    address_line1: Optional[str]=None
    address_line2: Optional[str]=None
    city: Optional[str]=None
    postal_code: Optional[str]=None
    country_code: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    full_name: Optional[str]=None
    phone_number: Optional[str]=None
    address_line1: Optional[str]=None
    address_line2: Optional[str]=None
    city: Optional[str]=None
    postal_code: Optional[str]=None
    country_code: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostShopWishlists(BaseModel):
    user_id: int = Field(...)
    shop_product_id: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutShopWishlistsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    shop_product_id: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostShopOrderItems(BaseModel):
    shop_order_id: Union[int, float] = Field(...)
    shop_product_id: Union[int, float] = Field(...)
    quantity: Union[int, float] = Field(...)
    unit_price_amount: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutShopOrderItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    shop_order_id: Union[int, float] = Field(...)
    shop_product_id: Union[int, float] = Field(...)
    quantity: Union[int, float] = Field(...)
    unit_price_amount: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostShopPromotions(BaseModel):
    code: str = Field(..., max_length=50)
    discount_percent: Union[int, float] = Field(...)
    expires_at_dt: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutShopPromotionsId(BaseModel):
    id: str = Field(..., max_length=100)
    code: str = Field(..., max_length=50)
    discount_percent: Union[int, float] = Field(...)
    expires_at_dt: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostShopOrders(BaseModel):
    user_id: Union[int, float] = Field(...)
    total_amount: Any = Field(...)
    discount_code: Optional[str]=None
    shipping_address_text: Optional[str]=None
    payment_status: Optional[str]=None
    order_status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutShopOrdersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    total_amount: Any = Field(...)
    discount_code: Optional[str]=None
    shipping_address_text: Optional[str]=None
    payment_status: Optional[str]=None
    order_status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostShopProducts(BaseModel):
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    category: Optional[str]=None
    price_amount: Any = Field(...)
    discount_price_amount: Optional[Any]=None
    stock_quantity: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    size_variants: Optional[str]=None
    color_variants: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutShopProductsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    category: Optional[str]=None
    price_amount: Any = Field(...)
    discount_price_amount: Optional[Any]=None
    stock_quantity: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    size_variants: Optional[str]=None
    color_variants: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    full_name: Optional[str]=None
    phone_number: Optional[str]=None
    address_line1: Optional[str]=None
    address_line2: Optional[str]=None
    city: Optional[str]=None
    postal_code: Optional[str]=None
    country_code: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    full_name: Optional[str]=None
    phone_number: Optional[str]=None
    address_line1: Optional[str]=None
    address_line2: Optional[str]=None
    city: Optional[str]=None
    postal_code: Optional[str]=None
    country_code: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetShopProductsIdQueryParams(BaseModel):
    """Query parameter validation for get_shop_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetShopWishlistsIdQueryParams(BaseModel):
    """Query parameter validation for get_shop_wishlists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetShopOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_shop_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteShopWishlistsIdQueryParams(BaseModel):
    """Query parameter validation for delete_shop_wishlists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteShopOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_shop_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetShopPromotionsIdQueryParams(BaseModel):
    """Query parameter validation for get_shop_promotions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteShopPromotionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_shop_promotions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetShopOrdersIdQueryParams(BaseModel):
    """Query parameter validation for get_shop_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteShopOrdersIdQueryParams(BaseModel):
    """Query parameter validation for delete_shop_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteShopProductsIdQueryParams(BaseModel):
    """Query parameter validation for delete_shop_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
