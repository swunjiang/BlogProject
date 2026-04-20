from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ORMModel(BaseModel):
    # Pydantic v2 uses from_attributes=True as the orm_mode replacement.
    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    username: str | None = None


class UserBase(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(min_length=6, max_length=128)


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(ORMModel, UserBase):
    id: int
    is_active: bool
    created_at: datetime


class CategoryBase(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    description: str | None = Field(default=None, max_length=255)


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=80)
    description: str | None = Field(default=None, max_length=255)


class CategoryResponse(ORMModel, CategoryBase):
    id: int
    slug: str
    created_at: datetime


class TagBase(BaseModel):
    name: str = Field(min_length=1, max_length=80)


class TagCreate(TagBase):
    pass


class TagUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=80)


class TagResponse(ORMModel, TagBase):
    id: int
    slug: str
    created_at: datetime


class PostBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    summary: str | None = Field(default=None, max_length=500)
    content: str = Field(min_length=1)
    cover_url: str | None = Field(default=None, max_length=500)
    published: bool = False
    category_id: int | None = None
    tag_ids: list[int] = Field(default_factory=list)


class PostCreate(PostBase):
    pass


class PostUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    summary: str | None = Field(default=None, max_length=500)
    content: str | None = Field(default=None, min_length=1)
    cover_url: str | None = Field(default=None, max_length=500)
    published: bool | None = None
    category_id: int | None = None
    tag_ids: list[int] | None = None


class PostResponse(ORMModel):
    id: int
    title: str
    slug: str
    summary: str | None
    content: str
    cover_url: str | None
    published: bool
    author: UserResponse
    category: CategoryResponse | None
    tags: list[TagResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class PaginatedPosts(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[PostResponse]

