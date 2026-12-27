from sqlmodel import SQLModel, Session, create_engine
engine = create_engine("sqlite:///./twiggy.db", connect_args={"check_same_thread": False})
def init_db():
    SQLModel.metadata.create_all(engine)
def session_scope():
    with Session(engine) as s:
        yield s
