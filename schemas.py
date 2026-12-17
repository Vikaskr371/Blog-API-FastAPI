from pydantic import BaseModel

# Input Schemas

class Blog_Create(BaseModel):
    title:str
    content:str
#Output Schemas 
class BlogResponse(BaseModel):
    id:int
    title:str
    content:str

    class cofig:
        from_attributes:True