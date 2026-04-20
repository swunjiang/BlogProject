from datetime import datetime, timedelta, timezone
import re
from uuid import uuid4

from jose import jwt
from passlib.context import CryptContext
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

import models
from config import settings
from schemas import CategoryCreate, CategoryUpdate, PostCreate, PostUpdate, TagCreate, TagUpdate, UserCreate


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^\w\u4e00-\u9fa5]+", "-", value)
    value = re.sub(r"-+", "-", value).strip("-")
    return value or uuid4().hex[:12]


async def ensure_unique_slug(db: AsyncSession, model: type, base_value: str) -> str:
    base_slug = slugify(base_value)
    slug = base_slug
    counter = 2
    while True:
        result = await db.execute(select(model).where(model.slug == slug))
        if result.scalar_one_or_none() is None:
            return slug
        slug = f"{base_slug}-{counter}"
        counter += 1


async def get_user_by_username(db: AsyncSession, username: str) -> models.User | None:
    result = await db.execute(select(models.User).where(models.User.username == username))
    return result.scalar_one_or_none()


async def get_user_by_email(db: AsyncSession, email: str) -> models.User | None:
    result = await db.execute(select(models.User).where(models.User.email == email))
    return result.scalar_one_or_none()


async def create_user(db: AsyncSession, user_in: UserCreate) -> models.User:
    user = models.User(
        username=user_in.username,
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password),
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def authenticate_user(db: AsyncSession, username: str, password: str) -> models.User | None:
    user = await get_user_by_username(db, username)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user


async def list_categories(db: AsyncSession) -> list[models.Category]:
    result = await db.execute(select(models.Category).order_by(models.Category.name))
    return list(result.scalars().all())


async def get_category(db: AsyncSession, category_id: int) -> models.Category | None:
    return await db.get(models.Category, category_id)


async def create_category(db: AsyncSession, category_in: CategoryCreate) -> models.Category:
    category = models.Category(
        name=category_in.name,
        slug=await ensure_unique_slug(db, models.Category, category_in.name),
        description=category_in.description,
    )
    db.add(category)
    await db.commit()
    await db.refresh(category)
    return category


async def update_category(
    db: AsyncSession,
    category: models.Category,
    category_in: CategoryUpdate,
) -> models.Category:
    update_data = category_in.model_dump(exclude_unset=True)
    if "name" in update_data and update_data["name"] != category.name:
        category.slug = await ensure_unique_slug(db, models.Category, update_data["name"])
    for key, value in update_data.items():
        setattr(category, key, value)
    await db.commit()
    await db.refresh(category)
    return category


async def delete_category(db: AsyncSession, category: models.Category) -> None:
    await db.delete(category)
    await db.commit()


async def list_tags(db: AsyncSession) -> list[models.Tag]:
    result = await db.execute(select(models.Tag).order_by(models.Tag.name))
    return list(result.scalars().all())


async def get_tag(db: AsyncSession, tag_id: int) -> models.Tag | None:
    return await db.get(models.Tag, tag_id)


async def get_tags_by_ids(db: AsyncSession, tag_ids: list[int]) -> list[models.Tag]:
    if not tag_ids:
        return []
    result = await db.execute(select(models.Tag).where(models.Tag.id.in_(tag_ids)))
    return list(result.scalars().all())


async def create_tag(db: AsyncSession, tag_in: TagCreate) -> models.Tag:
    tag = models.Tag(
        name=tag_in.name,
        slug=await ensure_unique_slug(db, models.Tag, tag_in.name),
    )
    db.add(tag)
    await db.commit()
    await db.refresh(tag)
    return tag


async def update_tag(db: AsyncSession, tag: models.Tag, tag_in: TagUpdate) -> models.Tag:
    update_data = tag_in.model_dump(exclude_unset=True)
    if "name" in update_data and update_data["name"] != tag.name:
        tag.slug = await ensure_unique_slug(db, models.Tag, update_data["name"])
    for key, value in update_data.items():
        setattr(tag, key, value)
    await db.commit()
    await db.refresh(tag)
    return tag


async def delete_tag(db: AsyncSession, tag: models.Tag) -> None:
    await db.delete(tag)
    await db.commit()


def post_load_options():
    return (
        selectinload(models.Post.author),
        selectinload(models.Post.category),
        selectinload(models.Post.tags),
    )


async def get_post(db: AsyncSession, post_id: int) -> models.Post | None:
    result = await db.execute(
        select(models.Post)
        .where(models.Post.id == post_id)
        .options(*post_load_options())
    )
    return result.scalar_one_or_none()


async def list_posts(
    db: AsyncSession,
    page: int = 1,
    page_size: int = 10,
    published_only: bool = False,
    category_id: int | None = None,
    tag_id: int | None = None,
) -> tuple[int, list[models.Post]]:
    conditions = []
    if published_only:
        conditions.append(models.Post.published.is_(True))
    if category_id:
        conditions.append(models.Post.category_id == category_id)
    if tag_id:
        conditions.append(models.Post.tags.any(models.Tag.id == tag_id))

    total_stmt = select(func.count(models.Post.id))
    stmt = select(models.Post).options(*post_load_options())
    for condition in conditions:
        total_stmt = total_stmt.where(condition)
        stmt = stmt.where(condition)

    total = await db.scalar(total_stmt) or 0
    result = await db.execute(
        stmt.order_by(models.Post.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    return total, list(result.scalars().all())


async def create_post(db: AsyncSession, post_in: PostCreate, author_id: int) -> models.Post:
    post = models.Post(
        title=post_in.title,
        slug=await ensure_unique_slug(db, models.Post, post_in.title),
        summary=post_in.summary,
        content=post_in.content,
        cover_url=post_in.cover_url,
        published=post_in.published,
        category_id=post_in.category_id,
        author_id=author_id,
    )
    post.tags = await get_tags_by_ids(db, post_in.tag_ids)
    db.add(post)
    await db.commit()
    return await get_post(db, post.id)


async def update_post(db: AsyncSession, post: models.Post, post_in: PostUpdate) -> models.Post:
    update_data = post_in.model_dump(exclude_unset=True)
    tag_ids = update_data.pop("tag_ids", None)
    if "title" in update_data and update_data["title"] != post.title:
        post.slug = await ensure_unique_slug(db, models.Post, update_data["title"])
    for key, value in update_data.items():
        setattr(post, key, value)
    if tag_ids is not None:
        post.tags = await get_tags_by_ids(db, tag_ids)
    await db.commit()
    return await get_post(db, post.id)


async def delete_post(db: AsyncSession, post: models.Post) -> None:
    await db.delete(post)
    await db.commit()

