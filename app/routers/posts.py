from ..schemas import (
    Create_Post_Schema,
    Update_Post_Schema,
    Create_Post_Model,
    PostModel,
    PostOut,
)

from ..database import get_db
from .. import models, oauth2
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from fastapi import Depends, status, HTTPException, APIRouter
from typing import Optional


router = APIRouter(tags=["Posts"])


@router.get(
    "/get-all-posts", status_code=status.HTTP_200_OK, response_model=list[PostModel]
)
def get_all_posts(
    db: Session = Depends(get_db),
    current_user: dict = Depends(oauth2.get_current_user),
    skip: int = 0,
    limit: int = 3,
    search: str = "",
):
    PostModels = (
        db.query(models.Post)
        .filter(models.Post.title.ilike(f"%{search}%"))
        .offset(skip)
        .limit(limit)
        .all()
    )
    return PostModels


@router.get(
    "/get-posts", status_code=status.HTTP_200_OK, response_model=list[PostModel]
)
def get_posts(
    db: Session = Depends(get_db), current_user: dict = Depends(oauth2.get_current_user)
):

    posts = db.query(models.Post).filter(models.Post.user_id == current_user.id).all()
    return posts


@router.get(
    "/get-post-id/{id}",
    status_code=status.HTTP_200_OK,
    response_model=Create_Post_Schema,
)
def get_post_by_id(
    id: int,
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.get_current_user),
):
    post = db.query(models.Post).filter(models.Post.id == id).first()

    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cannot find the data with the id of {id}",
        )
    else:
        return post


@router.get(
    "/get-post-vote", status_code=status.HTTP_200_OK, response_model=list[PostOut]
)
def get_post_votes(
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.get_current_user),
    limit: int = 3,
    skip: int = 0,
):
    results = (
        db.query(models.Post, func.count(models.Votes.post_id).label("vote"))
        .join(models.Votes, models.Votes.post_id == models.Post.id, isouter=True)
        .group_by(models.Post.id)
        .limit(limit)
        .offset(skip)
        .all()
    )

    return results


@router.get("/get-posts-user", status_code=status.HTTP_200_OK)
def get_post_by_current_user(
    db: Session = Depends(get_db), current_user=Depends(oauth2.get_current_user)
):
    posts = db.query(models.Post).filter(models.Post.user_id == current_user.id).all()

    return posts


@router.post(
    "/create-post",
    status_code=status.HTTP_201_CREATED,
    response_model=Create_Post_Model,
)
def insert_posts(
    post: Create_Post_Schema,
    db: Session = Depends(get_db),
    current_user=Depends(oauth2.get_current_user),
):
    post_data = post.model_dump()

    try:

        if not post.title:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Please Insert A Post"
            )

        if not post.content:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Please Insert A Content",
            )

        if not current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Please provide the user credentials",
            )
        else:
            post_data["user_id"] = current_user.id
            new_post = models.Post(**post_data)

            db.add(new_post)
            db.commit()
            db.refresh(new_post)
            return new_post

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal Server Error. {e}",
        )


@router.put("/update-post/{id}", status_code=status.HTTP_200_OK)
def update_post(
    id: int,
    update_post: Update_Post_Schema,
    db: Session = Depends(get_db),
    current_user: dict = Depends(oauth2.get_current_user),
):
    post_query = db.query(models.Post).filter(models.Post.id == id)

    post = post_query.first()

    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id: {id} does not exist",
        )

    if not post.title:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing title. Please provide your title",
        )

    if not post.content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing content. Please provide the content",
        )

    post_query.update(
        {"title": update_post.title, "content": update_post.content},
        synchronize_session=False,
    )

    db.commit()

    return {"message": "data successfully updated", "data": post_query.first()}


@router.delete("/delete-post/{id}", status_code=status.HTTP_200_OK)
def delete_post(
    id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(oauth2.get_current_user),
):

    post = (
        db.query(models.Post)
        .filter(and_(models.Post.user_id == current_user.id, models.Post.id == id))
        .first()
    )

    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cannot find the post of user with the id {id}",
        )

    db.delete(post)
    db.commit()

    return {"status": "Successfully Deleted The Post"}
