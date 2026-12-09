import datetime

from google.protobuf import timestamp_pb2 as _timestamp_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class ItemAttributeCheck(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    ITEM_ATTRIBUTE_CHECK_UNSPECIFIED: _ClassVar[ItemAttributeCheck]
    ITEM_ATTRIBUTE_CHECK_NONE: _ClassVar[ItemAttributeCheck]
    ITEM_ATTRIBUTE_CHECK_EMAIL: _ClassVar[ItemAttributeCheck]
ITEM_ATTRIBUTE_CHECK_UNSPECIFIED: ItemAttributeCheck
ITEM_ATTRIBUTE_CHECK_NONE: ItemAttributeCheck
ITEM_ATTRIBUTE_CHECK_EMAIL: ItemAttributeCheck

class GetMerchantRequest(_message.Message):
    __slots__ = ("id", "alias")
    ID_FIELD_NUMBER: _ClassVar[int]
    ALIAS_FIELD_NUMBER: _ClassVar[int]
    id: int
    alias: str
    def __init__(self, id: _Optional[int] = ..., alias: _Optional[str] = ...) -> None: ...

class CreateMerchantRequest(_message.Message):
    __slots__ = ("alias", "config")
    ALIAS_FIELD_NUMBER: _ClassVar[int]
    CONFIG_FIELD_NUMBER: _ClassVar[int]
    alias: str
    config: MerchantConfig
    def __init__(self, alias: _Optional[str] = ..., config: _Optional[_Union[MerchantConfig, _Mapping]] = ...) -> None: ...

class UpdateMerchantRequest(_message.Message):
    __slots__ = ("id", "alias", "config")
    ID_FIELD_NUMBER: _ClassVar[int]
    ALIAS_FIELD_NUMBER: _ClassVar[int]
    CONFIG_FIELD_NUMBER: _ClassVar[int]
    id: int
    alias: str
    config: MerchantConfig
    def __init__(self, id: _Optional[int] = ..., alias: _Optional[str] = ..., config: _Optional[_Union[MerchantConfig, _Mapping]] = ...) -> None: ...

class DeleteMerchantRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: int
    def __init__(self, id: _Optional[int] = ...) -> None: ...

class MerchantResponse(_message.Message):
    __slots__ = ("id", "alias", "config", "created_at", "updated_at")
    ID_FIELD_NUMBER: _ClassVar[int]
    ALIAS_FIELD_NUMBER: _ClassVar[int]
    CONFIG_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    UPDATED_AT_FIELD_NUMBER: _ClassVar[int]
    id: int
    alias: str
    config: MerchantConfig
    created_at: _timestamp_pb2.Timestamp
    updated_at: _timestamp_pb2.Timestamp
    def __init__(self, id: _Optional[int] = ..., alias: _Optional[str] = ..., config: _Optional[_Union[MerchantConfig, _Mapping]] = ..., created_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., updated_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class MerchantCreatedResponse(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: int
    def __init__(self, id: _Optional[int] = ...) -> None: ...

class MerchantUpdatedResponse(_message.Message):
    __slots__ = ("updated_at",)
    UPDATED_AT_FIELD_NUMBER: _ClassVar[int]
    updated_at: _timestamp_pb2.Timestamp
    def __init__(self, updated_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class MerchantDeletedResponse(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class MerchantConfig(_message.Message):
    __slots__ = ("merchant", "banners", "pricing", "categories", "products", "items", "faq")
    class BannersEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    class PricingEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    MERCHANT_FIELD_NUMBER: _ClassVar[int]
    BANNERS_FIELD_NUMBER: _ClassVar[int]
    PRICING_FIELD_NUMBER: _ClassVar[int]
    CATEGORIES_FIELD_NUMBER: _ClassVar[int]
    PRODUCTS_FIELD_NUMBER: _ClassVar[int]
    ITEMS_FIELD_NUMBER: _ClassVar[int]
    FAQ_FIELD_NUMBER: _ClassVar[int]
    merchant: MerchantDetails
    banners: _containers.ScalarMap[str, str]
    pricing: _containers.ScalarMap[str, str]
    categories: _containers.RepeatedCompositeFieldContainer[Category]
    products: _containers.RepeatedCompositeFieldContainer[Product]
    items: _containers.RepeatedCompositeFieldContainer[Item]
    faq: _containers.RepeatedCompositeFieldContainer[FaqEntry]
    def __init__(self, merchant: _Optional[_Union[MerchantDetails, _Mapping]] = ..., banners: _Optional[_Mapping[str, str]] = ..., pricing: _Optional[_Mapping[str, str]] = ..., categories: _Optional[_Iterable[_Union[Category, _Mapping]]] = ..., products: _Optional[_Iterable[_Union[Product, _Mapping]]] = ..., items: _Optional[_Iterable[_Union[Item, _Mapping]]] = ..., faq: _Optional[_Iterable[_Union[FaqEntry, _Mapping]]] = ...) -> None: ...

class MerchantDetails(_message.Message):
    __slots__ = ("terminal_key", "terminal_password", "token", "review_chat_id", "title", "description", "public_channel_url", "review_channel_url", "support_greeting")
    TERMINAL_KEY_FIELD_NUMBER: _ClassVar[int]
    TERMINAL_PASSWORD_FIELD_NUMBER: _ClassVar[int]
    TOKEN_FIELD_NUMBER: _ClassVar[int]
    REVIEW_CHAT_ID_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    PUBLIC_CHANNEL_URL_FIELD_NUMBER: _ClassVar[int]
    REVIEW_CHANNEL_URL_FIELD_NUMBER: _ClassVar[int]
    SUPPORT_GREETING_FIELD_NUMBER: _ClassVar[int]
    terminal_key: str
    terminal_password: str
    token: str
    review_chat_id: int
    title: str
    description: str
    public_channel_url: str
    review_channel_url: str
    support_greeting: str
    def __init__(self, terminal_key: _Optional[str] = ..., terminal_password: _Optional[str] = ..., token: _Optional[str] = ..., review_chat_id: _Optional[int] = ..., title: _Optional[str] = ..., description: _Optional[str] = ..., public_channel_url: _Optional[str] = ..., review_channel_url: _Optional[str] = ..., support_greeting: _Optional[str] = ...) -> None: ...

class Category(_message.Message):
    __slots__ = ("id", "name")
    ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    id: str
    name: str
    def __init__(self, id: _Optional[str] = ..., name: _Optional[str] = ...) -> None: ...

class Product(_message.Message):
    __slots__ = ("id", "title", "description", "category_id", "item_description", "item_warning", "item_greeting", "item_attributes")
    ID_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    CATEGORY_ID_FIELD_NUMBER: _ClassVar[int]
    ITEM_DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    ITEM_WARNING_FIELD_NUMBER: _ClassVar[int]
    ITEM_GREETING_FIELD_NUMBER: _ClassVar[int]
    ITEM_ATTRIBUTES_FIELD_NUMBER: _ClassVar[int]
    id: str
    title: str
    description: str
    category_id: str
    item_description: str
    item_warning: str
    item_greeting: str
    item_attributes: _containers.RepeatedCompositeFieldContainer[ItemAttribute]
    def __init__(self, id: _Optional[str] = ..., title: _Optional[str] = ..., description: _Optional[str] = ..., category_id: _Optional[str] = ..., item_description: _Optional[str] = ..., item_warning: _Optional[str] = ..., item_greeting: _Optional[str] = ..., item_attributes: _Optional[_Iterable[_Union[ItemAttribute, _Mapping]]] = ...) -> None: ...

class Item(_message.Message):
    __slots__ = ("id", "title", "product_id", "description", "warning", "greeting", "attributes", "duration")
    ID_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    PRODUCT_ID_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    WARNING_FIELD_NUMBER: _ClassVar[int]
    GREETING_FIELD_NUMBER: _ClassVar[int]
    ATTRIBUTES_FIELD_NUMBER: _ClassVar[int]
    DURATION_FIELD_NUMBER: _ClassVar[int]
    id: str
    title: str
    product_id: str
    description: str
    warning: str
    greeting: str
    attributes: _containers.RepeatedCompositeFieldContainer[ItemAttribute]
    duration: int
    def __init__(self, id: _Optional[str] = ..., title: _Optional[str] = ..., product_id: _Optional[str] = ..., description: _Optional[str] = ..., warning: _Optional[str] = ..., greeting: _Optional[str] = ..., attributes: _Optional[_Iterable[_Union[ItemAttribute, _Mapping]]] = ..., duration: _Optional[int] = ...) -> None: ...

class ItemAttribute(_message.Message):
    __slots__ = ("id", "name", "text", "check")
    ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    TEXT_FIELD_NUMBER: _ClassVar[int]
    CHECK_FIELD_NUMBER: _ClassVar[int]
    id: str
    name: str
    text: str
    check: ItemAttributeCheck
    def __init__(self, id: _Optional[str] = ..., name: _Optional[str] = ..., text: _Optional[str] = ..., check: _Optional[_Union[ItemAttributeCheck, str]] = ...) -> None: ...

class FaqEntry(_message.Message):
    __slots__ = ("question", "answer")
    QUESTION_FIELD_NUMBER: _ClassVar[int]
    ANSWER_FIELD_NUMBER: _ClassVar[int]
    question: str
    answer: str
    def __init__(self, question: _Optional[str] = ..., answer: _Optional[str] = ...) -> None: ...

class MerchantRef(_message.Message):
    __slots__ = ("id", "alias")
    ID_FIELD_NUMBER: _ClassVar[int]
    ALIAS_FIELD_NUMBER: _ClassVar[int]
    id: int
    alias: str
    def __init__(self, id: _Optional[int] = ..., alias: _Optional[str] = ...) -> None: ...

class ListCategoriesRequest(_message.Message):
    __slots__ = ("merchant",)
    MERCHANT_FIELD_NUMBER: _ClassVar[int]
    merchant: MerchantRef
    def __init__(self, merchant: _Optional[_Union[MerchantRef, _Mapping]] = ...) -> None: ...

class ListCategoriesResponse(_message.Message):
    __slots__ = ("categories",)
    CATEGORIES_FIELD_NUMBER: _ClassVar[int]
    categories: _containers.RepeatedCompositeFieldContainer[Category]
    def __init__(self, categories: _Optional[_Iterable[_Union[Category, _Mapping]]] = ...) -> None: ...

class ListProductsRequest(_message.Message):
    __slots__ = ("merchant", "category_ids")
    MERCHANT_FIELD_NUMBER: _ClassVar[int]
    CATEGORY_IDS_FIELD_NUMBER: _ClassVar[int]
    merchant: MerchantRef
    category_ids: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, merchant: _Optional[_Union[MerchantRef, _Mapping]] = ..., category_ids: _Optional[_Iterable[str]] = ...) -> None: ...

class ListProductsResponse(_message.Message):
    __slots__ = ("products",)
    PRODUCTS_FIELD_NUMBER: _ClassVar[int]
    products: _containers.RepeatedCompositeFieldContainer[Product]
    def __init__(self, products: _Optional[_Iterable[_Union[Product, _Mapping]]] = ...) -> None: ...

class ListItemsRequest(_message.Message):
    __slots__ = ("merchant", "product_ids")
    MERCHANT_FIELD_NUMBER: _ClassVar[int]
    PRODUCT_IDS_FIELD_NUMBER: _ClassVar[int]
    merchant: MerchantRef
    product_ids: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, merchant: _Optional[_Union[MerchantRef, _Mapping]] = ..., product_ids: _Optional[_Iterable[str]] = ...) -> None: ...

class ListItemsResponse(_message.Message):
    __slots__ = ("items", "pricing")
    class PricingEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    ITEMS_FIELD_NUMBER: _ClassVar[int]
    PRICING_FIELD_NUMBER: _ClassVar[int]
    items: _containers.RepeatedCompositeFieldContainer[Item]
    pricing: _containers.ScalarMap[str, str]
    def __init__(self, items: _Optional[_Iterable[_Union[Item, _Mapping]]] = ..., pricing: _Optional[_Mapping[str, str]] = ...) -> None: ...

class GetItemRequest(_message.Message):
    __slots__ = ("merchant", "item_id")
    MERCHANT_FIELD_NUMBER: _ClassVar[int]
    ITEM_ID_FIELD_NUMBER: _ClassVar[int]
    merchant: MerchantRef
    item_id: str
    def __init__(self, merchant: _Optional[_Union[MerchantRef, _Mapping]] = ..., item_id: _Optional[str] = ...) -> None: ...

class GetItemResponse(_message.Message):
    __slots__ = ("item", "price")
    ITEM_FIELD_NUMBER: _ClassVar[int]
    PRICE_FIELD_NUMBER: _ClassVar[int]
    item: Item
    price: str
    def __init__(self, item: _Optional[_Union[Item, _Mapping]] = ..., price: _Optional[str] = ...) -> None: ...
