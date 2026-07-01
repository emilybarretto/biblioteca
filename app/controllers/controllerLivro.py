from app.models import Livro
from app import db


class ControllerLivro:

    @staticmethod
    def getAllBooks():
        return Livro.query.order_by(Livro.titulo).all()

    @staticmethod
    def getBookById(id):
        return Livro.query.get(id)

    @staticmethod
    def filtrarLivros(titulo='', categoria=''):
        """RF10: consulta ao acervo com filtros de busca rápida."""

        query = Livro.query

        if titulo:
            query = query.filter(
                Livro.titulo.ilike(f'%{titulo}%')
            )

        if categoria:
            query = query.filter(
                Livro.categoria.ilike(f'%{categoria}%')
            )

        return query.order_by(Livro.titulo).all()

    @staticmethod
    def isbnExiste(isbn, excluir_id=None):
        """RF05: não permite ISBN duplicado."""

        query = Livro.query.filter(Livro.isbn == isbn)

        if excluir_id:
            query = query.filter(Livro.id != excluir_id)

        return query.first() is not None

    @staticmethod
    def criarLivro(isbn, titulo, autor, categoria, editora, ano, quantidade_total):
        """RF04: cadastro de livros. A quantidade disponível nasce igual à total."""

        livro = Livro(
            isbn=isbn,
            titulo=titulo,
            autor=autor,
            categoria=categoria,
            editora=editora,
            ano=ano,
            quantidade_total=quantidade_total,
            quantidade_disponivel=quantidade_total
        )

        db.session.add(livro)
        db.session.commit()

        return livro

    @staticmethod
    def atualizarLivro(livro, isbn, titulo, autor, categoria, editora, ano, quantidade_total):
        """RF04: edição de livros, preservando a coerência do estoque (RF09)."""

        emprestados = livro.quantidade_total - livro.quantidade_disponivel

        livro.isbn = isbn
        livro.titulo = titulo
        livro.autor = autor
        livro.categoria = categoria
        livro.editora = editora
        livro.ano = ano
        livro.quantidade_total = quantidade_total
        livro.quantidade_disponivel = max(quantidade_total - emprestados, 0)

        db.session.commit()

        return livro

    @staticmethod
    def deleteBook(id):

        livro = Livro.query.get(id)

        if not livro:
            return None

        if any(e.status in ('ATIVO', 'ATRASADO') for e in livro.emprestimos):
            return False

        titulo = livro.titulo

        db.session.delete(livro)
        db.session.commit()

        return titulo

    @staticmethod
    def getCategorias():
        categorias = db.session.query(Livro.categoria).distinct().order_by(Livro.categoria).all()
        return [c[0] for c in categorias]

    @staticmethod
    def contagemPorCategoria():
        """RF14: quantidade total de livros (títulos) por categoria."""

        resultado = (
            db.session.query(Livro.categoria, db.func.count(Livro.id))
            .group_by(Livro.categoria)
            .order_by(Livro.categoria)
            .all()
        )

        return resultado
