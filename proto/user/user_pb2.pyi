from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Optional as _Optional

DESCRIPTOR: _descriptor.FileDescriptor

class GetUserRequest(_message.Message):
    __slots__ = ("telegram_id",)
    TELEGRAM_ID_FIELD_NUMBER: _ClassVar[int]
    telegram_id: str
    def __init__(self, telegram_id: _Optional[str] = ...) -> None: ...

class CreateUserRequest(_message.Message):
    __slots__ = ("telegram_id",)
    TELEGRAM_ID_FIELD_NUMBER: _ClassVar[int]
    telegram_id: str
    def __init__(self, telegram_id: _Optional[str] = ...) -> None: ...

class DeleteUserRequest(_message.Message):
    __slots__ = ("telegram_id",)
    TELEGRAM_ID_FIELD_NUMBER: _ClassVar[int]
    telegram_id: str
    def __init__(self, telegram_id: _Optional[str] = ...) -> None: ...

class UserResponse(_message.Message):
    __slots__ = ("id", "role", "telegram_id", "created_at", "updated_at")
    ID_FIELD_NUMBER: _ClassVar[int]
    ROLE_FIELD_NUMBER: _ClassVar[int]
    TELEGRAM_ID_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    UPDATED_AT_FIELD_NUMBER: _ClassVar[int]
    id: int
    role: str
    telegram_id: str
    created_at: str
    updated_at: str
    def __init__(self, id: _Optional[int] = ..., role: _Optional[str] = ..., telegram_id: _Optional[str] = ..., created_at: _Optional[str] = ..., updated_at: _Optional[str] = ...) -> None: ...

class UserCreatedResponse(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: int
    def __init__(self, id: _Optional[int] = ...) -> None: ...

class UserDeletedResponse(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...
