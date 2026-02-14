from sqlalchemy import Column, Integer, String, LargeBinary, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String(100), unique=True)
    email = Column(String(150), unique=True)
    password_hash = Column(LargeBinary, nullable=False)

    public_key = Column(LargeBinary, nullable=False)
    enc_private_key = Column(LargeBinary, nullable=False)
    private_key_nonce = Column(LargeBinary, nullable=False)


class FileRecord(Base):
    __tablename__ = "files"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer, ForeignKey("users.id"))

    filename = Column(String(500), nullable=False)
    enc_file_path = Column(String(500), nullable=False)

    aes_key = Column(LargeBinary, nullable=False)
    aes_nonce = Column(LargeBinary, nullable=False)

    user = relationship("User")
