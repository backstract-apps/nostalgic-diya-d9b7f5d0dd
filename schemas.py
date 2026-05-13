from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class BookListingImages(BaseModel):
    listing_id: int
    image_url: str
    display_order: int
    created_at_dt: Optional[Any]=None


class ReadBookListingImages(BaseModel):
    listing_id: int
    image_url: str
    display_order: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BookListings(BaseModel):
    seller_id: int
    title: str
    author: str
    isbn: Optional[str]=None
    genre: Optional[str]=None
    description: Optional[str]=None
    price: float
    stock_quantity: int
    condition: str
    status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadBookListings(BaseModel):
    seller_id: int
    title: str
    author: str
    isbn: Optional[str]=None
    genre: Optional[str]=None
    description: Optional[str]=None
    price: float
    stock_quantity: int
    condition: str
    status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GalleryPhotos(BaseModel):
    uploaded_by: int
    image_url: str
    caption: Optional[str]=None
    album_tag: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadGalleryPhotos(BaseModel):
    uploaded_by: int
    image_url: str
    caption: Optional[str]=None
    album_tag: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OrderItems(BaseModel):
    order_id: int
    listing_id: int
    quantity: int
    price_at_purchase: float


class ReadOrderItems(BaseModel):
    order_id: int
    listing_id: int
    quantity: int
    price_at_purchase: float
    class Config:
        from_attributes = True


class Orders(BaseModel):
    buyer_id: int
    total_amount: float
    shipping_address: str
    status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadOrders(BaseModel):
    buyer_id: int
    total_amount: float
    shipping_address: str
    status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    name: str
    role: str
    profile_photo: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    name: str
    role: str
    profile_photo: Optional[str]=None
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


class Wishlists(BaseModel):
    user_id: int
    listing_id: int
    created_at_dt: Optional[Any]=None


class ReadWishlists(BaseModel):
    user_id: int
    listing_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostOrders(BaseModel):
    buyer_id: Union[int, float] = Field(...)
    total_amount: Any = Field(...)
    shipping_address: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOrdersId(BaseModel):
    id: str = Field(..., max_length=100)
    buyer_id: Union[int, float] = Field(...)
    total_amount: Any = Field(...)
    shipping_address: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    role: str = Field(..., max_length=20)
    profile_photo: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    role: str = Field(..., max_length=20)
    profile_photo: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBookListings(BaseModel):
    seller_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    author: str = Field(..., max_length=255)
    isbn: Optional[str]=None
    genre: Optional[str]=None
    description: Optional[str]=None
    price: Any = Field(...)
    stock_quantity: Union[int, float] = Field(...)
    condition: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBookListingsId(BaseModel):
    id: str = Field(..., max_length=100)
    seller_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    author: str = Field(..., max_length=255)
    isbn: Optional[str]=None
    genre: Optional[str]=None
    description: Optional[str]=None
    price: Any = Field(...)
    stock_quantity: Union[int, float] = Field(...)
    condition: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBookListingImages(BaseModel):
    listing_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=100)
    display_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBookListingImagesId(BaseModel):
    id: str = Field(..., max_length=100)
    listing_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=100)
    display_order: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWishlists(BaseModel):
    user_id: Union[int, float] = Field(...)
    listing_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWishlistsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    listing_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOrderItems(BaseModel):
    order_id: Union[int, float] = Field(...)
    listing_id: Union[int, float] = Field(...)
    quantity: Union[int, float] = Field(...)
    price_at_purchase: Any = Field(...)

    class Config:
        from_attributes = True



class PutOrderItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    order_id: Union[int, float] = Field(...)
    listing_id: Union[int, float] = Field(...)
    quantity: Union[int, float] = Field(...)
    price_at_purchase: Any = Field(...)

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



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostGalleryPhotos(BaseModel):
    uploaded_by: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=100)
    caption: Optional[str]=None
    album_tag: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGalleryPhotosId(BaseModel):
    id: str = Field(..., max_length=100)
    uploaded_by: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=100)
    caption: Optional[str]=None
    album_tag: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetOrdersIdQueryParams(BaseModel):
    """Query parameter validation for get_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOrdersIdQueryParams(BaseModel):
    """Query parameter validation for delete_orders_id"""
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


class GetBookListingsIdQueryParams(BaseModel):
    """Query parameter validation for get_book_listings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBookListingImagesIdQueryParams(BaseModel):
    """Query parameter validation for get_book_listing_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBookListingImagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_book_listing_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWishlistsIdQueryParams(BaseModel):
    """Query parameter validation for get_wishlists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWishlistsIdQueryParams(BaseModel):
    """Query parameter validation for delete_wishlists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBookListingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_book_listings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_order_items_id"""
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


class DeleteOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGalleryPhotosIdQueryParams(BaseModel):
    """Query parameter validation for get_gallery_photos_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGalleryPhotosIdQueryParams(BaseModel):
    """Query parameter validation for delete_gallery_photos_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
