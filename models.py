from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class BookListingImages(Base):
    __tablename__ = "book_listing_images"

    id = Column(Integer, primary_key=True, autoincrement=True)
    listing_id = Column(Integer)
    image_url = Column(String)
    display_order = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BookListings(Base):
    __tablename__ = "book_listings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    seller_id = Column(Integer)
    title = Column(String)
    author = Column(String)
    isbn = Column(String, nullable=True)
    genre = Column(String, nullable=True)
    description = Column(String, nullable=True)
    price = Column(Float)
    stock_quantity = Column(Integer)
    condition = Column(String)
    status = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GalleryPhotos(Base):
    __tablename__ = "gallery_photos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    uploaded_by = Column(Integer)
    image_url = Column(String)
    caption = Column(String, nullable=True)
    album_tag = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class OrderItems(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer)
    listing_id = Column(Integer)
    quantity = Column(Integer)
    price_at_purchase = Column(Float)


class Orders(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    buyer_id = Column(Integer)
    total_amount = Column(Float)
    shipping_address = Column(String)
    status = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProfiles(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    role = Column(String)
    profile_photo = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Wishlists(Base):
    __tablename__ = "wishlists"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    listing_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


