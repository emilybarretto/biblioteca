"""Geração de relatórios em PDF do BiblioTech (usa reportlab)."""

import io
from datetime import datetime

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer
)


def gerar_pdf_acervo(livros):
    """Gera um PDF com a listagem completa do acervo de livros (RF04/RF10)."""

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
        leftMargin=1.5 * cm,
        rightMargin=1.5 * cm
    )

    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph('BiblioTech — Relatório do Acervo', styles['Title']))
    story.append(Paragraph(
        f'Gerado em {datetime.now().strftime("%d/%m/%Y %H:%M")} — Total de títulos: {len(livros)}',
        styles['Normal']
    ))
    story.append(Spacer(1, 12))

    cabecalho = ['ISBN', 'Título', 'Autor(es)', 'Categoria', 'Editora', 'Ano', 'Total', 'Disponível']
    dados = [cabecalho]

    for livro in livros:
        dados.append([
            livro.isbn,
            livro.titulo,
            livro.autor,
            livro.categoria,
            livro.editora,
            str(livro.ano) if livro.ano else '-',
            str(livro.quantidade_total),
            str(livro.quantidade_disponivel)
        ])

    if len(dados) == 1:
        dados.append(['-', 'Nenhum livro cadastrado', '-', '-', '-', '-', '-', '-'])

    tabela = Table(dados, repeatRows=1)

    tabela.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0d6efd')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f2f2f2')]),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (5, 0), (7, -1), 'CENTER'),
    ]))

    story.append(tabela)

    doc.build(story)

    pdf_bytes = buffer.getvalue()
    buffer.close()

    return pdf_bytes
