from fastapi import FastAPI,Depends,HTTPException,Query
from sqlalchemy.orm import Session
from database import engine,Sessionlocal
from auth import Create_token, verify_token
import models,schemas

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

#Login Api
@app.post("/login")
def login():
    return{
        "access_token":Create_token({"user":"admin"}),
        "token_type":"bearer"
    }

#DB DEpendency
def get_db():
    db = Sessionlocal()
    try:
        yield db
    finally:
        db.close()
#Home Route
@app.get("/")
def home():
    return {
        "message": "Blog API Started"
    }

#Create Blog(Protected)

@app.post("/blogs",response_model=schemas.BlogResponse)
def create_blog(blog:schemas.Blog_Create, db:Session = Depends(get_db), user = Depends(verify_token)):
    new_blog = models.Blog(
        title = blog.title,
        content = blog.content
    )
    db.add(new_blog)
    db.commit()
    db.refresh(new_blog)
    return new_blog

#Read all blogs

@app.get("/blogs")
def get_blogs(page:int=1, limit:int =5, search:str=Query(default=""),
              db:Session = Depends(get_db)):
    query = db.query(models.Blog)
    if search:
        query = query.filter(models.Blog.title.ilike(f"%{search}%"))
    total = query.count()
    start = (page-1)* limit
    blogs = query.offset(start).limit(limit).all()
    return {
        "page":page,
        "limit": limit,
        "total":total,
        "data":blogs
        }

#Read one Blog

@app.get("/blogs/{id}", response_model= schemas.BlogResponse)

def get_blog(id:int, db:Session=Depends(get_db)):
    blog = db.query(models.Blog).filter(models.Blog.id == id).first()

    if not blog:
        raise HTTPException(status_code = 404, detail= "Blog Not Found")
    return blog

#Update Blog with id 
@app.put("/blogs/{id}", response_model= schemas.BlogResponse)
def update_blog(id:int, blog:schemas.Blog_Create, db:Session = Depends(get_db)):
    existing_blog = db.query(models.Blog).filter(models.Blog.id==id).first()

    if not existing_blog:
        raise HTTPException(status_code=404, detail="Blog not Found")
    existing_blog.title = blog.title
    existing_blog.content = blog.content

    db.commit()
    return existing_blog

#Delete Blog(Protected)

@app.delete("/blog/{id}")
def delete_blog(id:int, db:Session = Depends(get_db), user = Depends(verify_token)):
    blog = db.query(models.Blog).filter(models.Blog.id == id)

    if not blog.first():
        raise HTTPException(status_code=404, detail= "Blog not found")

    blog.delete()
    db.commit()

    return{
        "message":"Blog deleted Successful"
    }