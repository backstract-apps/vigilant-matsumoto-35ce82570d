from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """ir_GqIeGdyIFnJPvKg0mdHuAEdflbjcGVCnBRcK75jw="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_shop_products(
    request: Request,
    db: Session,
):

    query = db.query(models.ShopProducts)

    shop_products_all = query.all()
    shop_products_all = (
        [new_data.to_dict() for new_data in shop_products_all]
        if shop_products_all
        else shop_products_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_products_all": shop_products_all},
    }
    return res


async def get_shop_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopProducts)
    query = query.filter(and_(models.ShopProducts.id == id))

    shop_products_one = query.first()

    shop_products_one = (
        (
            shop_products_one.to_dict()
            if hasattr(shop_products_one, "to_dict")
            else vars(shop_products_one)
        )
        if shop_products_one
        else shop_products_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_products_one": shop_products_one},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_shop_wishlists(
    request: Request,
    db: Session,
):

    query = db.query(models.ShopWishlists)

    shop_wishlists_all = query.all()
    shop_wishlists_all = (
        [new_data.to_dict() for new_data in shop_wishlists_all]
        if shop_wishlists_all
        else shop_wishlists_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_wishlists_all": shop_wishlists_all},
    }
    return res


async def get_shop_wishlists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopWishlists)
    query = query.filter(and_(models.ShopWishlists.id == id))

    shop_wishlists_one = query.first()

    shop_wishlists_one = (
        (
            shop_wishlists_one.to_dict()
            if hasattr(shop_wishlists_one, "to_dict")
            else vars(shop_wishlists_one)
        )
        if shop_wishlists_one
        else shop_wishlists_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_wishlists_one": shop_wishlists_one},
    }
    return res


async def get_shop_order_items(
    request: Request,
    db: Session,
):

    query = db.query(models.ShopOrderItems)

    shop_order_items_all = query.all()
    shop_order_items_all = (
        [new_data.to_dict() for new_data in shop_order_items_all]
        if shop_order_items_all
        else shop_order_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_order_items_all": shop_order_items_all},
    }
    return res


async def post_shop_wishlists(
    request: Request,
    db: Session,
    raw_data: schemas.PostShopWishlists,
):
    user_id: Union[int, float] = raw_data.user_id
    shop_product_id: Union[int, float] = raw_data.shop_product_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "shop_product_id": shop_product_id,
    }
    new_shop_wishlists = models.ShopWishlists(**record_to_be_added)
    db.add(new_shop_wishlists)
    db.commit()
    db.refresh(new_shop_wishlists)
    shop_wishlists_inserted_record = new_shop_wishlists.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_wishlists_inserted_record": shop_wishlists_inserted_record},
    }
    return res


async def get_shop_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopOrderItems)
    query = query.filter(and_(models.ShopOrderItems.id == id))

    shop_order_items_one = query.first()

    shop_order_items_one = (
        (
            shop_order_items_one.to_dict()
            if hasattr(shop_order_items_one, "to_dict")
            else vars(shop_order_items_one)
        )
        if shop_order_items_one
        else shop_order_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_order_items_one": shop_order_items_one},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def put_shop_wishlists_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutShopWishlistsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    shop_product_id: Union[int, float] = raw_data.shop_product_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ShopWishlists)
    query = query.filter(and_(models.ShopWishlists.id == id))
    shop_wishlists_edited_record = query.first()

    if shop_wishlists_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "shop_product_id": shop_product_id,
        }.items():
            setattr(shop_wishlists_edited_record, key, value)

        db.commit()

        db.refresh(shop_wishlists_edited_record)

        shop_wishlists_edited_record = (
            shop_wishlists_edited_record.to_dict()
            if hasattr(shop_wishlists_edited_record, "to_dict")
            else vars(shop_wishlists_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_wishlists_edited_record": shop_wishlists_edited_record},
    }
    return res


async def delete_shop_wishlists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopWishlists)
    query = query.filter(and_(models.ShopWishlists.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        shop_wishlists_deleted = record_to_delete.to_dict()
    else:
        shop_wishlists_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_wishlists_deleted": shop_wishlists_deleted},
    }
    return res


async def post_shop_order_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostShopOrderItems,
):
    shop_order_id: Union[int, float] = raw_data.shop_order_id
    shop_product_id: Union[int, float] = raw_data.shop_product_id
    quantity: Union[int, float] = raw_data.quantity
    unit_price_amount: float = raw_data.unit_price_amount
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "quantity": quantity,
        "created_at_dt": created_at_dt,
        "shop_order_id": shop_order_id,
        "shop_product_id": shop_product_id,
        "unit_price_amount": unit_price_amount,
    }
    new_shop_order_items = models.ShopOrderItems(**record_to_be_added)
    db.add(new_shop_order_items)
    db.commit()
    db.refresh(new_shop_order_items)
    shop_order_items_inserted_record = new_shop_order_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_order_items_inserted_record": shop_order_items_inserted_record},
    }
    return res


async def put_shop_order_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutShopOrderItemsId,
):
    id: str = raw_data.id
    shop_order_id: Union[int, float] = raw_data.shop_order_id
    shop_product_id: Union[int, float] = raw_data.shop_product_id
    quantity: Union[int, float] = raw_data.quantity
    unit_price_amount: float = raw_data.unit_price_amount
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ShopOrderItems)
    query = query.filter(and_(models.ShopOrderItems.id == id))
    shop_order_items_edited_record = query.first()

    if shop_order_items_edited_record:
        for key, value in {
            "id": id,
            "quantity": quantity,
            "created_at_dt": created_at_dt,
            "shop_order_id": shop_order_id,
            "shop_product_id": shop_product_id,
            "unit_price_amount": unit_price_amount,
        }.items():
            setattr(shop_order_items_edited_record, key, value)

        db.commit()

        db.refresh(shop_order_items_edited_record)

        shop_order_items_edited_record = (
            shop_order_items_edited_record.to_dict()
            if hasattr(shop_order_items_edited_record, "to_dict")
            else vars(shop_order_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_order_items_edited_record": shop_order_items_edited_record},
    }
    return res


async def delete_shop_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopOrderItems)
    query = query.filter(and_(models.ShopOrderItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        shop_order_items_deleted = record_to_delete.to_dict()
    else:
        shop_order_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_order_items_deleted": shop_order_items_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJrZXRhbnZlbGlwNEBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICI4YWYwZmQ1ZjQ1N2M0MmQ2OGM3Y2RkYWYzMTZkNDViMyIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJLZXRhblZlbGlwIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgyOTgyOTQ0LCAiZXhwaXJ5X3RpbWUiOiAxNzgyOTgyOTQ0fe_e0MYteZQ-YV5KAv1pKtCiWDMm16fy9mEMPgkkfHG5-NaZsU9TM0ZBfZSbuywelY-hQvHsoZIHQX6qiVgdgQU",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_550643485d73426f815f95a738b9ff64",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_shop_promotions(
    request: Request,
    db: Session,
):

    query = db.query(models.ShopPromotions)

    shop_promotions_all = query.all()
    shop_promotions_all = (
        [new_data.to_dict() for new_data in shop_promotions_all]
        if shop_promotions_all
        else shop_promotions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_promotions_all": shop_promotions_all},
    }
    return res


async def get_shop_promotions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopPromotions)
    query = query.filter(and_(models.ShopPromotions.id == id))

    shop_promotions_one = query.first()

    shop_promotions_one = (
        (
            shop_promotions_one.to_dict()
            if hasattr(shop_promotions_one, "to_dict")
            else vars(shop_promotions_one)
        )
        if shop_promotions_one
        else shop_promotions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_promotions_one": shop_promotions_one},
    }
    return res


async def post_shop_promotions(
    request: Request,
    db: Session,
    raw_data: schemas.PostShopPromotions,
):
    code: str = raw_data.code
    discount_percent: Union[int, float] = raw_data.discount_percent
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "code": code,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
        "updated_at_dt": updated_at_dt,
        "discount_percent": discount_percent,
    }
    new_shop_promotions = models.ShopPromotions(**record_to_be_added)
    db.add(new_shop_promotions)
    db.commit()
    db.refresh(new_shop_promotions)
    shop_promotions_inserted_record = new_shop_promotions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_promotions_inserted_record": shop_promotions_inserted_record},
    }
    return res


async def put_shop_promotions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutShopPromotionsId,
):
    id: str = raw_data.id
    code: str = raw_data.code
    discount_percent: Union[int, float] = raw_data.discount_percent
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ShopPromotions)
    query = query.filter(and_(models.ShopPromotions.id == id))
    shop_promotions_edited_record = query.first()

    if shop_promotions_edited_record:
        for key, value in {
            "id": id,
            "code": code,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
            "updated_at_dt": updated_at_dt,
            "discount_percent": discount_percent,
        }.items():
            setattr(shop_promotions_edited_record, key, value)

        db.commit()

        db.refresh(shop_promotions_edited_record)

        shop_promotions_edited_record = (
            shop_promotions_edited_record.to_dict()
            if hasattr(shop_promotions_edited_record, "to_dict")
            else vars(shop_promotions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_promotions_edited_record": shop_promotions_edited_record},
    }
    return res


async def get_shop_orders(
    request: Request,
    db: Session,
):

    query = db.query(models.ShopOrders)

    shop_orders_all = query.all()
    shop_orders_all = (
        [new_data.to_dict() for new_data in shop_orders_all]
        if shop_orders_all
        else shop_orders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_orders_all": shop_orders_all},
    }
    return res


async def delete_shop_promotions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopPromotions)
    query = query.filter(and_(models.ShopPromotions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        shop_promotions_deleted = record_to_delete.to_dict()
    else:
        shop_promotions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_promotions_deleted": shop_promotions_deleted},
    }
    return res


async def get_shop_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopOrders)
    query = query.filter(and_(models.ShopOrders.id == id))

    shop_orders_one = query.first()

    shop_orders_one = (
        (
            shop_orders_one.to_dict()
            if hasattr(shop_orders_one, "to_dict")
            else vars(shop_orders_one)
        )
        if shop_orders_one
        else shop_orders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_orders_one": shop_orders_one},
    }
    return res


async def post_shop_orders(
    request: Request,
    db: Session,
    raw_data: schemas.PostShopOrders,
):
    user_id: Union[int, float] = raw_data.user_id
    total_amount: float = raw_data.total_amount
    discount_code: str = raw_data.discount_code
    shipping_address_text: str = raw_data.shipping_address_text
    payment_status: str = raw_data.payment_status
    order_status: str = raw_data.order_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "order_status": order_status,
        "total_amount": total_amount,
        "created_at_dt": created_at_dt,
        "discount_code": discount_code,
        "updated_at_dt": updated_at_dt,
        "payment_status": payment_status,
        "shipping_address_text": shipping_address_text,
    }
    new_shop_orders = models.ShopOrders(**record_to_be_added)
    db.add(new_shop_orders)
    db.commit()
    db.refresh(new_shop_orders)
    shop_orders_inserted_record = new_shop_orders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_orders_inserted_record": shop_orders_inserted_record},
    }
    return res


async def put_shop_orders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutShopOrdersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    total_amount: float = raw_data.total_amount
    discount_code: str = raw_data.discount_code
    shipping_address_text: str = raw_data.shipping_address_text
    payment_status: str = raw_data.payment_status
    order_status: str = raw_data.order_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ShopOrders)
    query = query.filter(and_(models.ShopOrders.id == id))
    shop_orders_edited_record = query.first()

    if shop_orders_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "order_status": order_status,
            "total_amount": total_amount,
            "created_at_dt": created_at_dt,
            "discount_code": discount_code,
            "updated_at_dt": updated_at_dt,
            "payment_status": payment_status,
            "shipping_address_text": shipping_address_text,
        }.items():
            setattr(shop_orders_edited_record, key, value)

        db.commit()

        db.refresh(shop_orders_edited_record)

        shop_orders_edited_record = (
            shop_orders_edited_record.to_dict()
            if hasattr(shop_orders_edited_record, "to_dict")
            else vars(shop_orders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_orders_edited_record": shop_orders_edited_record},
    }
    return res


async def delete_shop_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopOrders)
    query = query.filter(and_(models.ShopOrders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        shop_orders_deleted = record_to_delete.to_dict()
    else:
        shop_orders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_orders_deleted": shop_orders_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """ir_GqIeGdyIFnJPvKg0mdHuAEdflbjcGVCnBRcK75jw="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_shop_products(
    request: Request,
    db: Session,
    raw_data: schemas.PostShopProducts,
):
    name: str = raw_data.name
    description: str = raw_data.description
    category: str = raw_data.category
    price_amount: float = raw_data.price_amount
    discount_price_amount: float = raw_data.discount_price_amount
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    is_featured: Union[int, float] = raw_data.is_featured
    image_url: str = raw_data.image_url
    size_variants: str = raw_data.size_variants
    color_variants: str = raw_data.color_variants
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "category": category,
        "image_url": image_url,
        "description": description,
        "is_featured": is_featured,
        "price_amount": price_amount,
        "created_at_dt": created_at_dt,
        "size_variants": size_variants,
        "updated_at_dt": updated_at_dt,
        "color_variants": color_variants,
        "stock_quantity": stock_quantity,
        "discount_price_amount": discount_price_amount,
    }
    new_shop_products = models.ShopProducts(**record_to_be_added)
    db.add(new_shop_products)
    db.commit()
    db.refresh(new_shop_products)
    shop_products_inserted_record = new_shop_products.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_products_inserted_record": shop_products_inserted_record},
    }
    return res


async def put_shop_products_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutShopProductsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    category: str = raw_data.category
    price_amount: float = raw_data.price_amount
    discount_price_amount: float = raw_data.discount_price_amount
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    is_featured: Union[int, float] = raw_data.is_featured
    image_url: str = raw_data.image_url
    size_variants: str = raw_data.size_variants
    color_variants: str = raw_data.color_variants
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ShopProducts)
    query = query.filter(and_(models.ShopProducts.id == id))
    shop_products_edited_record = query.first()

    if shop_products_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "category": category,
            "image_url": image_url,
            "description": description,
            "is_featured": is_featured,
            "price_amount": price_amount,
            "created_at_dt": created_at_dt,
            "size_variants": size_variants,
            "updated_at_dt": updated_at_dt,
            "color_variants": color_variants,
            "stock_quantity": stock_quantity,
            "discount_price_amount": discount_price_amount,
        }.items():
            setattr(shop_products_edited_record, key, value)

        db.commit()

        db.refresh(shop_products_edited_record)

        shop_products_edited_record = (
            shop_products_edited_record.to_dict()
            if hasattr(shop_products_edited_record, "to_dict")
            else vars(shop_products_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_products_edited_record": shop_products_edited_record},
    }
    return res


async def delete_shop_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopProducts)
    query = query.filter(and_(models.ShopProducts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        shop_products_deleted = record_to_delete.to_dict()
    else:
        shop_products_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_products_deleted": shop_products_deleted},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone_number: str = raw_data.phone_number
    address_line1: str = raw_data.address_line1
    address_line2: str = raw_data.address_line2
    city: str = raw_data.city
    postal_code: str = raw_data.postal_code
    country_code: str = raw_data.country_code
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "city": city,
        "role": role,
        "user_id": user_id,
        "full_name": full_name,
        "postal_code": postal_code,
        "country_code": country_code,
        "phone_number": phone_number,
        "address_line1": address_line1,
        "address_line2": address_line2,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone_number: str = raw_data.phone_number
    address_line1: str = raw_data.address_line1
    address_line2: str = raw_data.address_line2
    city: str = raw_data.city
    postal_code: str = raw_data.postal_code
    country_code: str = raw_data.country_code
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "city": city,
            "role": role,
            "user_id": user_id,
            "full_name": full_name,
            "postal_code": postal_code,
            "country_code": country_code,
            "phone_number": phone_number,
            "address_line1": address_line1,
            "address_line2": address_line2,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """ir_GqIeGdyIFnJPvKg0mdHuAEdflbjcGVCnBRcK75jw=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
