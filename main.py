from fastapi import  FastAPI, Depends, HTTPException
from schemas import Todo as TodoSchema, TodoCreate
from sqlalchemy.orm import Session 
from database import SessionLocal, Base, engine  
from models import Todo
Base.metadata.create_all(bind=engine)

app = FastAPI()

#Dependency for DB session
def get_db():
    db = SessionLocal()
    try:
        yield db #return statement
    finally:
        db.close()

#Post_create Todo Task
@app.post("/todos", response_model=TodoSchema)
def create(todo: TodoCreate, db: Session = Depends(get_db)):
    db_todo = Todo(**todo.dict())
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo

#GET - All Todos
@app.get("/todos", response_model=list[TodoSchema])
def read_todos(db: Session = Depends(get_db)):
    return db.query(Todo).all()

#GET - Single todo
@app.get("/todos/{todo_id}", response_model=TodoSchema)
def read_single(todo_id: int, db: Session = Depends(get_db)):
    value = db.query(Todo).filter(Todo.id == todo_id).first()
    if not value:
        raise HTTPException(status_code=404, detail="Data not found")
    return value

#Put - Update Todo
@app.put("/todos/{todo_id}", response_model=TodoSchema)
def update_todo(todo_id: int, updated: TodoCreate, db: Session = Depends(get_db)):
    value = db.query(Todo).filter(Todo.id == todo_id).first()
    if not value:
        raise HTTPException(status_code=404,detail="Data not found")
    for key, values in updated.dict().items():
        setattr(value, key, values)
    db.commit()
    db.refresh(value)
    return value

#DELETE - Delete Todo
@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int, db: Session = Depends(get_db)):
    value = db.query(Todo).filter(Todo.id == todo_id).first()
    if not value:
        raise HTTPException(status_code=404,detail="Data not found")
    db.delete(value)
    db.commit()
    return {"message":"Todo deleted successfully"}
