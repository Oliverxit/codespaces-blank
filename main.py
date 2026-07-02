def main():
    print("Hello from codespaces-blank!")


if __name__ == "__main__":
    main()
from contextlib import asynccontextmanager
from fastapi import FastAPI

import models                         # importa os modelos p/ registrá-los no Base
from database import Base, engine

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)   # cria as tabelas no Supabase
    yield                                    # (executa uma vez, ao iniciar)

app = FastAPI(lifespan=lifespan)
from fastapi import Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

# serve a pasta static/ (CSS, imagens) na URL /static
app.mount('/static', StaticFiles(directory='static'), name='static')

# aponta para a pasta com os arquivos .html
templates = Jinja2Templates(directory='templates')


from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session

import models
from database import Base, engine, get_session


@app.get('/')                               # raiz → redireciona para a lista
def home():
    return RedirectResponse(url='/filmes')


@app.get('/filmes')
def listar(request: Request, session: Session = Depends(get_session)):
    filmes = session.scalars(select(models.Filme)).all()
    return templates.TemplateResponse(request, 'lista.html', {'filmes': filmes})

# CREATE — formulário vazio
@app.get('/filmes/novo')
def form_novo(request: Request, session: Session = Depends(get_session)):
    generos = session.scalars(select(models.Genero)).all()
    return templates.TemplateResponse(
        request, 'form.html', {'filme': None, 'generos': generos})

# CREATE — grava no banco
@app.post('/filmes')
def criar(
    titulo: str = Form(...), diretor: str = Form(...), ano: int = Form(...),
    genero_id: int = Form(...),            # agora recebe o id do gênero
    nota: float = Form(0), assistido: bool = Form(False),
    session: Session = Depends(get_session),
):
    filme = models.Filme(titulo=titulo, diretor=diretor, ano=ano,
                         genero_id=genero_id, nota=nota, assistido=assistido)
    session.add(filme); session.commit()
    return RedirectResponse(url='/filmes', status_code=303)


@app.get('/filmes/{filme_id}/editar')
def form_editar(filme_id: int, request: Request, session: Session = Depends(get_session)):
    filme = session.get(models.Filme, filme_id)
    generos = session.scalars(select(models.Genero)).all()   # lista p/ o <select>
    return templates.TemplateResponse(
        request, 'form.html', {'filme': filme, 'generos': generos})

# UPDATE — salva as alterações
@app.post('/filmes/{filme_id}/editar')
def atualizar(
    filme_id: int,
    titulo: str = Form(...), diretor: str = Form(...), ano: int = Form(...),
    genero_id: int = Form(...),            # agora recebe o id do gênero
    nota: float = Form(0), assistido: bool = Form(False),
    session: Session = Depends(get_session),
):
    filme = session.get(models.Filme, filme_id)
    filme.titulo, filme.diretor, filme.ano = titulo, diretor, ano
    filme.genero_id, filme.nota, filme.assistido = genero_id, nota, assistido
    session.commit()
    return RedirectResponse(url='/filmes', status_code=303)

# DELETE — remove do banco
@app.post('/filmes/{filme_id}/excluir')
def excluir(filme_id: int, session: Session = Depends(get_session)):
    filme = session.get(models.Filme, filme_id)
    session.delete(filme)
    session.commit()
    return RedirectResponse(url='/filmes', status_code=303)
