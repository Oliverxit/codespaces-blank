from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship

from database import Base


class Genero(Base):
    __tablename__ = "generos"

    id = Column(Integer, primary_key=True)
    nome = Column(String, nullable=False)

    jogos = relationship("Jogo", back_populates="genero")


class Jogo(Base):
    __tablename__ = "jogos"

    id = Column(Integer, primary_key=True)

    titulo = Column(String, nullable=False)
    desenvolvedora = Column(String, nullable=False)
    ano = Column(Integer)
    plataforma = Column(String)

    genero_id = Column(Integer, ForeignKey("generos.id"))
    genero = relationship("Genero", back_populates="jogos")

    nota = Column(Float)
    zerado = Column(Boolean, default=False)