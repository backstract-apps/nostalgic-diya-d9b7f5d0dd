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


async def get_orders(
    request: Request,
    db: Session,
):

    query = db.query(models.Orders)

    orders_all = query.all()
    orders_all = (
        [new_data.to_dict() for new_data in orders_all] if orders_all else orders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_all": orders_all},
    }
    return res


async def get_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Orders)
    query = query.filter(and_(models.Orders.id == id))

    orders_one = query.first()

    orders_one = (
        (orders_one.to_dict() if hasattr(orders_one, "to_dict") else vars(orders_one))
        if orders_one
        else orders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_one": orders_one},
    }
    return res


async def post_orders(
    request: Request,
    db: Session,
    raw_data: schemas.PostOrders,
):
    buyer_id: Union[int, float] = raw_data.buyer_id
    total_amount: float = raw_data.total_amount
    shipping_address: str = raw_data.shipping_address
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "buyer_id": buyer_id,
        "total_amount": total_amount,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "shipping_address": shipping_address,
    }
    new_orders = models.Orders(**record_to_be_added)
    db.add(new_orders)
    db.commit()
    db.refresh(new_orders)
    orders_inserted_record = new_orders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_inserted_record": orders_inserted_record},
    }
    return res


async def put_orders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOrdersId,
):
    id: str = raw_data.id
    buyer_id: Union[int, float] = raw_data.buyer_id
    total_amount: float = raw_data.total_amount
    shipping_address: str = raw_data.shipping_address
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Orders)
    query = query.filter(and_(models.Orders.id == id))
    orders_edited_record = query.first()

    if orders_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "buyer_id": buyer_id,
            "total_amount": total_amount,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "shipping_address": shipping_address,
        }.items():
            setattr(orders_edited_record, key, value)

        db.commit()

        db.refresh(orders_edited_record)

        orders_edited_record = (
            orders_edited_record.to_dict()
            if hasattr(orders_edited_record, "to_dict")
            else vars(orders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_edited_record": orders_edited_record},
    }
    return res


async def delete_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Orders)
    query = query.filter(and_(models.Orders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        orders_deleted = record_to_delete.to_dict()
    else:
        orders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_deleted": orders_deleted},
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
    name: str = raw_data.name
    role: str = raw_data.role
    profile_photo: str = raw_data.profile_photo
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "role": role,
        "user_id": user_id,
        "profile_photo": profile_photo,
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
    name: str = raw_data.name
    role: str = raw_data.role
    profile_photo: str = raw_data.profile_photo
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "role": role,
            "user_id": user_id,
            "profile_photo": profile_photo,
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


async def get_book_listings(
    request: Request,
    db: Session,
):

    query = db.query(models.BookListings)

    book_listings_all = query.all()
    book_listings_all = (
        [new_data.to_dict() for new_data in book_listings_all]
        if book_listings_all
        else book_listings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"book_listings_all": book_listings_all},
    }
    return res


async def get_book_listings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BookListings)
    query = query.filter(and_(models.BookListings.id == id))

    book_listings_one = query.first()

    book_listings_one = (
        (
            book_listings_one.to_dict()
            if hasattr(book_listings_one, "to_dict")
            else vars(book_listings_one)
        )
        if book_listings_one
        else book_listings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"book_listings_one": book_listings_one},
    }
    return res


async def post_book_listings(
    request: Request,
    db: Session,
    raw_data: schemas.PostBookListings,
):
    seller_id: Union[int, float] = raw_data.seller_id
    title: str = raw_data.title
    author: str = raw_data.author
    isbn: str = raw_data.isbn
    genre: str = raw_data.genre
    description: str = raw_data.description
    price: float = raw_data.price
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    condition: str = raw_data.condition
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "isbn": isbn,
        "genre": genre,
        "price": price,
        "title": title,
        "author": author,
        "status": status,
        "condition": condition,
        "seller_id": seller_id,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "stock_quantity": stock_quantity,
    }
    new_book_listings = models.BookListings(**record_to_be_added)
    db.add(new_book_listings)
    db.commit()
    db.refresh(new_book_listings)
    book_listings_inserted_record = new_book_listings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"book_listings_inserted_record": book_listings_inserted_record},
    }
    return res


async def put_book_listings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBookListingsId,
):
    id: str = raw_data.id
    seller_id: Union[int, float] = raw_data.seller_id
    title: str = raw_data.title
    author: str = raw_data.author
    isbn: str = raw_data.isbn
    genre: str = raw_data.genre
    description: str = raw_data.description
    price: float = raw_data.price
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    condition: str = raw_data.condition
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.BookListings)
    query = query.filter(and_(models.BookListings.id == id))
    book_listings_edited_record = query.first()

    if book_listings_edited_record:
        for key, value in {
            "id": id,
            "isbn": isbn,
            "genre": genre,
            "price": price,
            "title": title,
            "author": author,
            "status": status,
            "condition": condition,
            "seller_id": seller_id,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "stock_quantity": stock_quantity,
        }.items():
            setattr(book_listings_edited_record, key, value)

        db.commit()

        db.refresh(book_listings_edited_record)

        book_listings_edited_record = (
            book_listings_edited_record.to_dict()
            if hasattr(book_listings_edited_record, "to_dict")
            else vars(book_listings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"book_listings_edited_record": book_listings_edited_record},
    }
    return res


async def get_book_listing_images(
    request: Request,
    db: Session,
):

    query = db.query(models.BookListingImages)

    book_listing_images_all = query.all()
    book_listing_images_all = (
        [new_data.to_dict() for new_data in book_listing_images_all]
        if book_listing_images_all
        else book_listing_images_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"book_listing_images_all": book_listing_images_all},
    }
    return res


async def get_book_listing_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BookListingImages)
    query = query.filter(and_(models.BookListingImages.id == id))

    book_listing_images_one = query.first()

    book_listing_images_one = (
        (
            book_listing_images_one.to_dict()
            if hasattr(book_listing_images_one, "to_dict")
            else vars(book_listing_images_one)
        )
        if book_listing_images_one
        else book_listing_images_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"book_listing_images_one": book_listing_images_one},
    }
    return res


async def post_book_listing_images(
    request: Request,
    db: Session,
    raw_data: schemas.PostBookListingImages,
):
    listing_id: Union[int, float] = raw_data.listing_id
    image_url: str = raw_data.image_url
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "image_url": image_url,
        "listing_id": listing_id,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
    }
    new_book_listing_images = models.BookListingImages(**record_to_be_added)
    db.add(new_book_listing_images)
    db.commit()
    db.refresh(new_book_listing_images)
    book_listing_images_inserted_record = new_book_listing_images.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "book_listing_images_inserted_record": book_listing_images_inserted_record
        },
    }
    return res


async def put_book_listing_images_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBookListingImagesId,
):
    id: str = raw_data.id
    listing_id: Union[int, float] = raw_data.listing_id
    image_url: str = raw_data.image_url
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.BookListingImages)
    query = query.filter(and_(models.BookListingImages.id == id))
    book_listing_images_edited_record = query.first()

    if book_listing_images_edited_record:
        for key, value in {
            "id": id,
            "image_url": image_url,
            "listing_id": listing_id,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
        }.items():
            setattr(book_listing_images_edited_record, key, value)

        db.commit()

        db.refresh(book_listing_images_edited_record)

        book_listing_images_edited_record = (
            book_listing_images_edited_record.to_dict()
            if hasattr(book_listing_images_edited_record, "to_dict")
            else vars(book_listing_images_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "book_listing_images_edited_record": book_listing_images_edited_record
        },
    }
    return res


async def delete_book_listing_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BookListingImages)
    query = query.filter(and_(models.BookListingImages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        book_listing_images_deleted = record_to_delete.to_dict()
    else:
        book_listing_images_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"book_listing_images_deleted": book_listing_images_deleted},
    }
    return res


async def get_wishlists(
    request: Request,
    db: Session,
):

    query = db.query(models.Wishlists)

    wishlists_all = query.all()
    wishlists_all = (
        [new_data.to_dict() for new_data in wishlists_all]
        if wishlists_all
        else wishlists_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlists_all": wishlists_all},
    }
    return res


async def get_wishlists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Wishlists)
    query = query.filter(and_(models.Wishlists.id == id))

    wishlists_one = query.first()

    wishlists_one = (
        (
            wishlists_one.to_dict()
            if hasattr(wishlists_one, "to_dict")
            else vars(wishlists_one)
        )
        if wishlists_one
        else wishlists_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlists_one": wishlists_one},
    }
    return res


async def post_wishlists(
    request: Request,
    db: Session,
    raw_data: schemas.PostWishlists,
):
    user_id: Union[int, float] = raw_data.user_id
    listing_id: Union[int, float] = raw_data.listing_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "listing_id": listing_id,
        "created_at_dt": created_at_dt,
    }
    new_wishlists = models.Wishlists(**record_to_be_added)
    db.add(new_wishlists)
    db.commit()
    db.refresh(new_wishlists)
    wishlists_inserted_record = new_wishlists.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlists_inserted_record": wishlists_inserted_record},
    }
    return res


async def put_wishlists_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWishlistsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    listing_id: Union[int, float] = raw_data.listing_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Wishlists)
    query = query.filter(and_(models.Wishlists.id == id))
    wishlists_edited_record = query.first()

    if wishlists_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "listing_id": listing_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(wishlists_edited_record, key, value)

        db.commit()

        db.refresh(wishlists_edited_record)

        wishlists_edited_record = (
            wishlists_edited_record.to_dict()
            if hasattr(wishlists_edited_record, "to_dict")
            else vars(wishlists_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlists_edited_record": wishlists_edited_record},
    }
    return res


async def delete_wishlists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Wishlists)
    query = query.filter(and_(models.Wishlists.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        wishlists_deleted = record_to_delete.to_dict()
    else:
        wishlists_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlists_deleted": wishlists_deleted},
    }
    return res


async def delete_book_listings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BookListings)
    query = query.filter(and_(models.BookListings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        book_listings_deleted = record_to_delete.to_dict()
    else:
        book_listings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"book_listings_deleted": book_listings_deleted},
    }
    return res


async def get_order_items(
    request: Request,
    db: Session,
):

    query = db.query(models.OrderItems)

    order_items_all = query.all()
    order_items_all = (
        [new_data.to_dict() for new_data in order_items_all]
        if order_items_all
        else order_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_all": order_items_all},
    }
    return res


async def get_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrderItems)
    query = query.filter(and_(models.OrderItems.id == id))

    order_items_one = query.first()

    order_items_one = (
        (
            order_items_one.to_dict()
            if hasattr(order_items_one, "to_dict")
            else vars(order_items_one)
        )
        if order_items_one
        else order_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_one": order_items_one},
    }
    return res


async def post_order_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostOrderItems,
):
    order_id: Union[int, float] = raw_data.order_id
    listing_id: Union[int, float] = raw_data.listing_id
    quantity: Union[int, float] = raw_data.quantity
    price_at_purchase: float = raw_data.price_at_purchase

    record_to_be_added = {
        "order_id": order_id,
        "quantity": quantity,
        "listing_id": listing_id,
        "price_at_purchase": price_at_purchase,
    }
    new_order_items = models.OrderItems(**record_to_be_added)
    db.add(new_order_items)
    db.commit()
    db.refresh(new_order_items)
    order_items_inserted_record = new_order_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_inserted_record": order_items_inserted_record},
    }
    return res


async def put_order_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOrderItemsId,
):
    id: str = raw_data.id
    order_id: Union[int, float] = raw_data.order_id
    listing_id: Union[int, float] = raw_data.listing_id
    quantity: Union[int, float] = raw_data.quantity
    price_at_purchase: float = raw_data.price_at_purchase

    query = db.query(models.OrderItems)
    query = query.filter(and_(models.OrderItems.id == id))
    order_items_edited_record = query.first()

    if order_items_edited_record:
        for key, value in {
            "id": id,
            "order_id": order_id,
            "quantity": quantity,
            "listing_id": listing_id,
            "price_at_purchase": price_at_purchase,
        }.items():
            setattr(order_items_edited_record, key, value)

        db.commit()

        db.refresh(order_items_edited_record)

        order_items_edited_record = (
            order_items_edited_record.to_dict()
            if hasattr(order_items_edited_record, "to_dict")
            else vars(order_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_edited_record": order_items_edited_record},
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


async def delete_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrderItems)
    query = query.filter(and_(models.OrderItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        order_items_deleted = record_to_delete.to_dict()
    else:
        order_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_deleted": order_items_deleted},
    }
    return res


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

    secret_key = """GWc2y6ezYcICkaWNNxjlb08YPzTfznu4LyAprH8EsO8="""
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


async def get_gallery_photos(
    request: Request,
    db: Session,
):

    query = db.query(models.GalleryPhotos)

    gallery_photos_all = query.all()
    gallery_photos_all = (
        [new_data.to_dict() for new_data in gallery_photos_all]
        if gallery_photos_all
        else gallery_photos_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gallery_photos_all": gallery_photos_all},
    }
    return res


async def get_gallery_photos_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GalleryPhotos)
    query = query.filter(and_(models.GalleryPhotos.id == id))

    gallery_photos_one = query.first()

    gallery_photos_one = (
        (
            gallery_photos_one.to_dict()
            if hasattr(gallery_photos_one, "to_dict")
            else vars(gallery_photos_one)
        )
        if gallery_photos_one
        else gallery_photos_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gallery_photos_one": gallery_photos_one},
    }
    return res


async def post_gallery_photos(
    request: Request,
    db: Session,
    raw_data: schemas.PostGalleryPhotos,
):
    uploaded_by: Union[int, float] = raw_data.uploaded_by
    image_url: str = raw_data.image_url
    caption: str = raw_data.caption
    album_tag: str = raw_data.album_tag
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "caption": caption,
        "album_tag": album_tag,
        "image_url": image_url,
        "uploaded_by": uploaded_by,
        "created_at_dt": created_at_dt,
    }
    new_gallery_photos = models.GalleryPhotos(**record_to_be_added)
    db.add(new_gallery_photos)
    db.commit()
    db.refresh(new_gallery_photos)
    gallery_photos_inserted_record = new_gallery_photos.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gallery_photos_inserted_record": gallery_photos_inserted_record},
    }
    return res


async def put_gallery_photos_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGalleryPhotosId,
):
    id: str = raw_data.id
    uploaded_by: Union[int, float] = raw_data.uploaded_by
    image_url: str = raw_data.image_url
    caption: str = raw_data.caption
    album_tag: str = raw_data.album_tag
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GalleryPhotos)
    query = query.filter(and_(models.GalleryPhotos.id == id))
    gallery_photos_edited_record = query.first()

    if gallery_photos_edited_record:
        for key, value in {
            "id": id,
            "caption": caption,
            "album_tag": album_tag,
            "image_url": image_url,
            "uploaded_by": uploaded_by,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(gallery_photos_edited_record, key, value)

        db.commit()

        db.refresh(gallery_photos_edited_record)

        gallery_photos_edited_record = (
            gallery_photos_edited_record.to_dict()
            if hasattr(gallery_photos_edited_record, "to_dict")
            else vars(gallery_photos_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gallery_photos_edited_record": gallery_photos_edited_record},
    }
    return res


async def delete_gallery_photos_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GalleryPhotos)
    query = query.filter(and_(models.GalleryPhotos.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        gallery_photos_deleted = record_to_delete.to_dict()
    else:
        gallery_photos_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gallery_photos_deleted": gallery_photos_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJtdXNpY3dpdGhzYWhhbjU1NTU1QGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjc0M2M2ZDliOGRiMzRiZjA5ZTQ4MjM4ODFhN2Q5YjY4IiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMTQiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIjc0M2M2ZDliOGRiMzRiZjA5ZTQ4MjM4ODFhN2Q5YjY4IiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzc5MjU3MjQ2LCAiZXhwaXJ5X3RpbWUiOiAxNzc5MjU3MjQ2fffnntSF1vh3ol48y6cP6B_Md9BQpHyp-jE7-xJ-rwmSuWjRsONs8X88Xi_AbRMCepeX5e2AB7ULs_LcT5fAWgk",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_666df2ec9e2e417aa2140aa4b2ff89ec",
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

    secret_key = """GWc2y6ezYcICkaWNNxjlb08YPzTfznu4LyAprH8EsO8="""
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
            """GWc2y6ezYcICkaWNNxjlb08YPzTfznu4LyAprH8EsO8=""",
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
