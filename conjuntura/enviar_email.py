"""Envia o relatório de conjuntura do mês pelo Gmail, com o PDF anexo.

O corpo é curto e em texto simples: o título, o primeiro parágrafo da abertura e, se o
verificador deixou apontamentos pendentes, uma linha por apontamento. Usa o SMTP do Gmail com
senha de app, sem conector.

Variáveis de ambiente (segredos do GitHub):
    GMAIL_USER          conta que envia
    GMAIL_APP_PASSWORD  senha de app dessa conta (16 caracteres)
    EMAIL_DESTINO       destinatários, separados por vírgula
    LINK_CORRECOES      opcional: link do pull request com as correções do mês

Uso, da raiz do projeto:
    python conjuntura/enviar_email.py            # envia
    python conjuntura/enviar_email.py --teste    # grava saida/conjuntura/email-teste.eml, sem enviar
"""

import os
import re
import smtplib
import ssl
import sys
from email.message import EmailMessage
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / "saida" / "conjuntura"
LIMITE_MB = 24  # o Gmail recusa mensagens acima de 25 MB


def relatorio() -> Path:
    """O PDF mais recente do relatório de conjuntura; para se não houver."""
    pdfs = sorted(SAIDA.glob("relatorio-conjuntura-*.pdf"))
    if not pdfs:
        raise SystemExit(f"nenhum PDF do relatório em {SAIDA}")
    return pdfs[-1]


def titulo() -> str:
    """O título do relatório, de _relatorio.yml."""
    yml = (SAIDA / "_relatorio.yml").read_text(encoding="utf-8")
    return re.search(r'title: "(.*)"', yml).group(1)


def apontamentos() -> list[str]:
    """A tabela que sobrou da verificação final (ou da primeira, se não houve correção).

    Lê a última tabela com a coluna "Problema" (Seção | Trecho | Problema): na verificação final,
    as outras tabelas listam o que já foi corrigido. Devolve uma linha de texto simples por
    apontamento ("Seção: problema"), ou lista vazia quando a tabela só tem a linha "—".
    """
    for nome in ("verificacao-final.md", "apontamentos.md"):
        arquivo = SAIDA / nome
        if arquivo.exists():
            texto = arquivo.read_text(encoding="utf-8").strip()
            tabelas, atual = [], []
            for linha in texto.splitlines() + [""]:
                if linha.startswith("|"):
                    atual.append(linha)
                elif atual:
                    tabelas.append(atual)
                    atual = []
            pendentes = [t for t in tabelas if "Problema" in t[0] and "Situação" not in t[0]]
            if not pendentes:
                return []
            # cabeçalho e separador ficam de fora; linha só com "—" é tabela vazia
            corpo = [l for l in pendentes[-1][2:] if l.strip("| —-")]
            return [texto_simples(l) for l in corpo]
    return []


def texto_simples(linha: str) -> str:
    """Linha da tabela (Seção | Trecho | Problema) como "Seção: problema", sem marcação."""
    celulas = [c.strip() for c in linha.strip().strip("|").split("|")]
    secao, problema = celulas[0], celulas[-1]
    # só a primeira frase: o tipo e o fato; o detalhe fica no apontamentos.md da execução
    problema = re.split(r"(?<=[^0-9])\. ", problema)[0].rstrip(".") + "."
    return re.sub(r"[*`]", "", f"{secao}: {problema}")


def primeiro_paragrafo(texto: str) -> str:
    """O primeiro parágrafo da abertura, sem marcação."""
    return re.sub(r"[*`#_]", "", texto.strip().split("\n\n")[0]).strip()


def montar() -> EmailMessage:
    pdf = relatorio()
    abertura = primeiro_paragrafo((SAIDA / "abertura.md").read_text(encoding="utf-8"))
    pendentes = apontamentos()

    partes = [titulo(), "", abertura, "", "O relatório completo está no PDF anexo."]
    if pendentes:
        partes += ["", "Apontamentos do verificador que não foram corrigidos:"]
        partes += [f"{i}. {p}" for i, p in enumerate(pendentes, 1)]
    if os.environ.get("LINK_CORRECOES"):
        partes += ["", f"Correções de texto para revisar: {os.environ['LINK_CORRECOES']}"]
    partes += ["", "Análise Macro"]

    msg = EmailMessage()
    assunto = titulo() + (" [com apontamentos]" if pendentes else "")
    msg["Subject"] = assunto
    msg["From"] = os.environ.get("GMAIL_USER", "teste@exemplo.com")
    msg["To"] = os.environ.get("EMAIL_DESTINO", "teste@exemplo.com")
    msg.set_content("\n".join(partes))
    msg.add_attachment(pdf.read_bytes(), maintype="application", subtype="pdf", filename=pdf.name)
    tamanho = len(msg.as_bytes()) / 1e6
    if tamanho > LIMITE_MB:
        raise SystemExit(f"e-mail com {tamanho:.1f} MB, acima do limite de {LIMITE_MB} MB do Gmail")
    return msg


def main() -> None:
    msg = montar()
    if "--teste" in sys.argv:
        destino = SAIDA / "email-teste.eml"
        destino.write_bytes(msg.as_bytes())
        print(f"{destino} ({len(msg.as_bytes()) / 1e6:.1f} MB), assunto: {msg['Subject']}")
        return
    for var in ("GMAIL_USER", "GMAIL_APP_PASSWORD", "EMAIL_DESTINO"):
        if not os.environ.get(var):
            raise SystemExit(f"falta a variável de ambiente {var}")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context()) as smtp:
        smtp.login(os.environ["GMAIL_USER"], os.environ["GMAIL_APP_PASSWORD"])
        smtp.send_message(msg)
    print(f"enviado para {msg['To']}: {msg['Subject']}")


if __name__ == "__main__":
    main()
