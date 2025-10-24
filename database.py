from sqlmodel import SQLModel, create_engine, Session, Field
import os

class user(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    name: str 
    email: str

database = ("sqlite:///../mydb/mydb.db")
engine = create_engine(database, echo=True)

SQLModel.metadata.create_all(engine)


with Session(engine) as session:
    username = input(f"Enter nama:")
    useremail = input(f"Enter email:")
    new_user= user(name=username , email=useremail)
    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    session.close()
    print (f"Added user: {new_user}")
