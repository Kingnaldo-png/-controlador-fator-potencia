"""Corrige o modelo exportado com a imagem 'word/media/null' sem extensão (Word e python-docx recusam abrir)."""

import sys
import zipfile
from pathlib import Path

origem = Path(sys.argv[1])
destino = Path(sys.argv[2])

with zipfile.ZipFile(origem) as zin, zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as zout:
    for info in zin.infolist():
        dados = zin.read(info.filename)
        nome = info.filename
        if nome == "word/media/null":
            nome = "word/media/placeholder.png"
        elif nome.endswith(".rels"):
            dados = dados.replace(b'Target="media/null"', b'Target="media/placeholder.png"')
        zout.writestr(nome, dados)
print("ok", destino)
