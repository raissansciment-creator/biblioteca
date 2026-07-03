from fastapi import Depends, FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session

import models
from database import Base, engine, get_session

Base.metadata.create_all(bind=engine)

app = FastAPI()
app.mount('/static', StaticFiles(directory='static'), name='static')
templates = Jinja2Templates(directory='templates')


@app.get('/')
def home():
    return RedirectResponse(url='/livros')


@app.get('/livros')
def listar(request: Request, session: Session = Depends(get_session)):
    livros = session.scalars(select(models.Livro)).all()
    return templates.TemplateResponse(request, 'lista.html', {'livros': livros})


@app.get('/livros/novo')
def form_novo(request: Request, session: Session = Depends(get_session)):
    generos = session.scalars(select(models.Genero)).all()
    return templates.TemplateResponse(
        request, 'form.html', {'livro': None, 'generos': generos}
    )


@app.post('/livros')
def criar(
    titulo: str = Form(...),
    autor: str = Form(...),
    ano: int = Form(...),
    genero_id: int = Form(...),
    nota: float = Form(0),
    lido: bool = Form(False),
    session: Session = Depends(get_session),
):
    livro = models.Livro(
        titulo=titulo,
        autor=autor,
        ano=ano,
        genero_id=genero_id,
        nota=nota,
        lido=lido,
    )
    session.add(livro)
    session.commit()
    return RedirectResponse(url='/livros', status_code=303)


@app.get('/livros/{livro_id}/editar')
def form_editar(livro_id: int, request: Request, session: Session = Depends(get_session)):
    livro = session.get(models.Livro, livro_id)
    generos = session.scalars(select(models.Genero)).all()
    return templates.TemplateResponse(
        request, 'form.html', {'livro': livro, 'generos': generos}
    )


@app.post('/livros/{livro_id}/editar')
def atualizar(
    livro_id: int,
    titulo: str = Form(...),
    autor: str = Form(...),
    ano: int = Form(...),
    genero_id: int = Form(...),
    nota: float = Form(0),
    lido: bool = Form(False),
    session: Session = Depends(get_session),
):
    livro = session.get(models.Livro, livro_id)
    livro.titulo = titulo
    livro.autor = autor
    livro.ano = ano
    livro.genero_id = genero_id
    livro.nota = nota
    livro.lido = lido

    session.commit()
    return RedirectResponse(url='/livros', status_code=303)


@app.post('/livros/{livro_id}/excluir')
def excluir(livro_id: int, session: Session = Depends(get_session)):
    livro = session.get(models.Livro, livro_id)
    session.delete(livro)
    session.commit()
    return RedirectResponse(url='/livros', status_code=303)