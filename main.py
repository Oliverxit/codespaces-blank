from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from sqlalchemy import select
from sqlalchemy.orm import Session

import models
from database import Base, engine, get_session


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(lifespan=lifespan)

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")


@app.get("/")
def home():
    return RedirectResponse(url="/jogos")


# ==========================
# LISTAR JOGOS
# ==========================
@app.get("/jogos")
def listar(request: Request, session: Session = Depends(get_session)):
    jogos = session.scalars(select(models.Jogo)).all()

    return templates.TemplateResponse(
        request,
        "lista.html",
        {"jogos": jogos}
    )


# ==========================
# FORMULÁRIO NOVO JOGO
# ==========================
@app.get("/jogos/novo")
def form_novo(request: Request, session: Session = Depends(get_session)):
    generos = session.scalars(select(models.Genero)).all()

    return templates.TemplateResponse(
        request,
        "form.html",
        {
            "jogo": None,
            "generos": generos
        }
    )


# ==========================
# CADASTRAR JOGO
# ==========================
@app.post("/jogos")
def criar(
    titulo: str = Form(...),
    desenvolvedora: str = Form(...),
    ano: int = Form(...),
    plataforma: str = Form(...),
    genero_id: int = Form(...),
    nota: float = Form(0),
    zerado: bool = Form(False),
    session: Session = Depends(get_session),
):

    jogo = models.Jogo(
        titulo=titulo,
        desenvolvedora=desenvolvedora,
        ano=ano,
        plataforma=plataforma,
        genero_id=genero_id,
        nota=nota,
        zerado=zerado
    )

    session.add(jogo)
    session.commit()

    return RedirectResponse(url="/jogos", status_code=303)


# ==========================
# FORMULÁRIO EDITAR
# ==========================
@app.get("/jogos/{jogo_id}/editar")
def form_editar(
    jogo_id: int,
    request: Request,
    session: Session = Depends(get_session)
):

    jogo = session.get(models.Jogo, jogo_id)
    generos = session.scalars(select(models.Genero)).all()

    return templates.TemplateResponse(
        request,
        "form.html",
        {
            "jogo": jogo,
            "generos": generos
        }
    )


# ==========================
# ATUALIZAR
# ==========================
@app.post("/jogos/{jogo_id}/editar")
def atualizar(
    jogo_id: int,
    titulo: str = Form(...),
    desenvolvedora: str = Form(...),
    ano: int = Form(...),
    plataforma: str = Form(...),
    genero_id: int = Form(...),
    nota: float = Form(0),
    zerado: bool = Form(False),
    session: Session = Depends(get_session),
):

    jogo = session.get(models.Jogo, jogo_id)

    jogo.titulo = titulo
    jogo.desenvolvedora = desenvolvedora
    jogo.ano = ano
    jogo.plataforma = plataforma
    jogo.genero_id = genero_id
    jogo.nota = nota
    jogo.zerado = zerado

    session.commit()

    return RedirectResponse(url="/jogos", status_code=303)


# ==========================
# EXCLUIR
# ==========================
@app.post("/jogos/{jogo_id}/excluir")
def excluir(
    jogo_id: int,
    session: Session = Depends(get_session)
):

    jogo = session.get(models.Jogo, jogo_id)

    session.delete(jogo)
    session.commit()

    return RedirectResponse(url="/jogos", status_code=303)