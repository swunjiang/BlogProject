from contextlib import asynccontextmanager
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, FastAPI, File, HTTPException, Query, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.ext.asyncio import AsyncSession

import crud
import models
from config import settings
from database import init_db
from deps import get_active_user, get_db
from schemas import (
    CategoryCreate,
    CategoryResponse,
    CategoryUpdate,
    PaginatedPosts,
    PostCreate,
    PostResponse,
    PostUpdate,
    TagCreate,
    TagResponse,
    TagUpdate,
    Token,
    UserCreate,
    UserLogin,
    UserResponse,
)


BASE_DIR = Path(__file__).resolve().parent
MEDIA_ROOT = Path(settings.media_dir)
if not MEDIA_ROOT.is_absolute():
    MEDIA_ROOT = BASE_DIR / MEDIA_ROOT


@asynccontextmanager
async def lifespan(app: FastAPI):
    MEDIA_ROOT.mkdir(parents=True, exist_ok=True)
    if settings.auto_create_tables:
        await init_db()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.backend_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/media", StaticFiles(directory=MEDIA_ROOT), name="media")
api = APIRouter(prefix=settings.api_prefix)


def ensure_author(post: models.Post, user: models.User) -> None:
    if post.author_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="只能操作自己的文章")


@api.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}


@api.post("/auth/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    if await crud.get_user_by_username(db, user_in.username):
        raise HTTPException(status_code=409, detail="用户名已存在")
    if await crud.get_user_by_email(db, user_in.email):
        raise HTTPException(status_code=409, detail="邮箱已存在")
    return await crud.create_user(db, user_in)


@api.post("/auth/login", response_model=Token)
async def login(user_in: UserLogin, db: AsyncSession = Depends(get_db)):
    user = await crud.authenticate_user(db, user_in.username, user_in.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")
    token = crud.create_access_token({"sub": user.username})
    return Token(access_token=token)


@api.get("/auth/me", response_model=UserResponse)
async def me(current_user: models.User = Depends(get_active_user)):
    return current_user


@api.get("/categories", response_model=list[CategoryResponse])
async def get_categories(db: AsyncSession = Depends(get_db)):
    return await crud.list_categories(db)


@api.post("/categories", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
    category_in: CategoryCreate,
    db: AsyncSession = Depends(get_db),
    _: models.User = Depends(get_active_user),
):
    return await crud.create_category(db, category_in)


@api.put("/categories/{category_id}", response_model=CategoryResponse)
async def update_category(
    category_id: int,
    category_in: CategoryUpdate,
    db: AsyncSession = Depends(get_db),
    _: models.User = Depends(get_active_user),
):
    category = await crud.get_category(db, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在")
    return await crud.update_category(db, category, category_in)


@api.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
    category_id: int,
    db: AsyncSession = Depends(get_db),
    _: models.User = Depends(get_active_user),
):
    category = await crud.get_category(db, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在")
    await crud.delete_category(db, category)


@api.get("/tags", response_model=list[TagResponse])
async def get_tags(db: AsyncSession = Depends(get_db)):
    return await crud.list_tags(db)


@api.post("/tags", response_model=TagResponse, status_code=status.HTTP_201_CREATED)
async def create_tag(
    tag_in: TagCreate,
    db: AsyncSession = Depends(get_db),
    _: models.User = Depends(get_active_user),
):
    return await crud.create_tag(db, tag_in)


@api.put("/tags/{tag_id}", response_model=TagResponse)
async def update_tag(
    tag_id: int,
    tag_in: TagUpdate,
    db: AsyncSession = Depends(get_db),
    _: models.User = Depends(get_active_user),
):
    tag = await crud.get_tag(db, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="标签不存在")
    return await crud.update_tag(db, tag, tag_in)


@api.delete("/tags/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tag(
    tag_id: int,
    db: AsyncSession = Depends(get_db),
    _: models.User = Depends(get_active_user),
):
    tag = await crud.get_tag(db, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="标签不存在")
    await crud.delete_tag(db, tag)


@api.get("/posts", response_model=PaginatedPosts)
async def get_posts(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    published_only: bool = False,
    category_id: int | None = None,
    tag_id: int | None = None,
    db: AsyncSession = Depends(get_db),
):
    total, items = await crud.list_posts(
        db,
        page=page,
        page_size=page_size,
        published_only=published_only,
        category_id=category_id,
        tag_id=tag_id,
    )
    return PaginatedPosts(total=total, page=page, page_size=page_size, items=items)


@api.post("/posts", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
async def create_post(
    post_in: PostCreate,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_active_user),
):
    if post_in.category_id and not await crud.get_category(db, post_in.category_id):
        raise HTTPException(status_code=404, detail="分类不存在")
    return await crud.create_post(db, post_in, author_id=current_user.id)


@api.get("/posts/{post_id}", response_model=PostResponse)
async def get_post(post_id: int, db: AsyncSession = Depends(get_db)):
    post = await crud.get_post(db, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="文章不存在")
    return post


@api.put("/posts/{post_id}", response_model=PostResponse)
async def update_post(
    post_id: int,
    post_in: PostUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_active_user),
):
    post = await crud.get_post(db, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="文章不存在")
    ensure_author(post, current_user)
    if post_in.category_id and not await crud.get_category(db, post_in.category_id):
        raise HTTPException(status_code=404, detail="分类不存在")
    return await crud.update_post(db, post, post_in)


@api.delete("/posts/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(
    post_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_active_user),
):
    post = await crud.get_post(db, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="文章不存在")
    ensure_author(post, current_user)
    await crud.delete_post(db, post)


@api.post("/upload/images")
async def upload_images(
    files: list[UploadFile] = File(..., alias="file[]"),
    _: models.User = Depends(get_active_user),
):
    upload_dir = MEDIA_ROOT / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)

    succ_map: dict[str, str] = {}
    err_files: list[str] = []
    for file in files:
        if not file.content_type or not file.content_type.startswith("image/"):
            err_files.append(file.filename or "unknown")
            continue

        suffix = Path(file.filename or "").suffix.lower() or ".png"
        safe_name = f"{uuid4().hex}{suffix}"
        dest = upload_dir / safe_name
        content = await file.read()
        dest.write_bytes(content)
        succ_map[file.filename or safe_name] = f"/media/uploads/{safe_name}"

    return {
        "code": 0,
        "msg": "",
        "data": {
            "errFiles": err_files,
            "succMap": succ_map,
        },
    }


app.include_router(api)

