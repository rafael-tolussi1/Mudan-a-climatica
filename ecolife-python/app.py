"""
EcoLife - site de conscientização ambiental (Flask + SQLite).

Para rodar: python app.py  ->  http://127.0.0.1:5000
Erros aparecem no terminal, no arquivo erros.log e na página /erros.
"""


from __future__ import annotations

import logging
import random
import re
import secrets
import sqlite3
import os
import smtplib

from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from functools import wraps
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, flash, got_request_exception, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

import banco
import dados
import jogo


CAMINHO_ENV = Path(__file__).resolve().parent / ".env"

load_dotenv(dotenv_path=CAMINHO_ENV, override=True)

EMAIL_REMETENTE = os.getenv("EMAIL_REMETENTE")
EMAIL_SENHA = os.getenv("EMAIL_SENHA")

print("Arquivo .env encontrado:", CAMINHO_ENV.is_file())
print("E-mail encontrado:", bool(EMAIL_REMETENTE))
print("Senha encontrada:", bool(EMAIL_SENHA))

def enviar_codigo_email(destinatario, codigo):
    if not EMAIL_REMETENTE or not EMAIL_SENHA:
        raise RuntimeError("As configurações de e-mail não foram encontradas.")

    mensagem = EmailMessage()
    mensagem["Subject"] = "Confirme seu e-mail - EcoLife"
    mensagem["From"] = EMAIL_REMETENTE
    mensagem["To"] = destinatario

    mensagem.set_content(f"""
Olá!

Seu código de verificação do EcoLife é:

{codigo}

Esse código expira em 10 minutos.

Se você não solicitou esse cadastro, ignore este e-mail.

Equipe EcoLife
""")

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as servidor:
        servidor.starttls()
        servidor.login(EMAIL_REMETENTE, EMAIL_SENHA)
        servidor.send_message(mensagem)



# --- 1. Configuração ---

# True: mostra o erro completo no navegador (só enquanto programa).
# False: página de erro amigável (use na apresentação).
MODO_DESENVOLVIMENTO = False

PASTA = Path(__file__).resolve().parent
ARQUIVO_DE_ERROS = PASTA / "erros.log"
ARQUIVO_DA_CHAVE = PASTA / "chave_secreta.txt"

app = Flask(__name__)


def pegar_chave_secreta() -> str:
    """A chave secreta protege o cookie de login (para ninguém fingir ser outra pessoa)."""
    if not ARQUIVO_DA_CHAVE.exists():
        ARQUIVO_DA_CHAVE.write_text(secrets.token_hex(32), encoding="utf-8")
    return ARQUIVO_DA_CHAVE.read_text(encoding="utf-8").strip()


app.secret_key = pegar_chave_secreta()
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=30)

app.teardown_appcontext(banco.fechar)


# --- 2. Registro de erros ---

log = logging.getLogger("ecolife")
log.setLevel(logging.INFO)

_formato = logging.Formatter("%(asctime)s  [%(levelname)s]  %(message)s", "%d/%m/%Y %H:%M:%S")

_no_terminal = logging.StreamHandler()
_no_terminal.setFormatter(_formato)
log.addHandler(_no_terminal)

_no_arquivo = logging.FileHandler(ARQUIVO_DE_ERROS, encoding="utf-8")
_no_arquivo.setLevel(logging.WARNING)
_no_arquivo.setFormatter(_formato)
log.addHandler(_no_arquivo)


@app.errorhandler(404)
def pagina_nao_encontrada(erro):
    """Alguém abriu um endereço que não existe."""
    if request.path != "/favicon.ico":  # pedido automático do navegador
        log.warning("Página não encontrada: %s", request.path)
    return render_template("erro.html", codigo=404, titulo="Página não encontrada",
                           mensagem=f"O endereço {request.path} não existe no EcoLife."), 404


@app.errorhandler(405)
def metodo_nao_permitido(erro):
    """Alguém tentou abrir com GET uma rota que só aceita formulário (POST)."""
    log.warning("Método %s não permitido em %s", request.method, request.path)
    return render_template("erro.html", codigo=405, titulo="Ação não permitida",
                           mensagem="Essa página só funciona pelo botão do site."), 405


def registrar_erro(remetente, exception, **extra):
    """O Flask chama esta função TODA vez que o código dá um erro que ninguém tratou."""
    log.error("ERRO em %s %s -> %s: %s", request.method, request.path, type(exception).__name__, exception,
              exc_info=exception)


got_request_exception.connect(registrar_erro, app)


@app.errorhandler(500)
def erro_interno(erro):
    """Página mostrada quando o código dá erro e MODO_DESENVOLVIMENTO = False."""
    original = getattr(erro, "original_exception", None) or erro
    return render_template("erro.html", codigo=500, titulo="Ops! Algo deu errado",
                           mensagem="O erro foi registrado no terminal e no arquivo erros.log.",
                           tipo_do_erro=type(original).__name__, detalhe=str(original)), 500


# --- 3. Login ---

def usuario_logado_id():
    """Devolve o id do usuário logado, ou None se ninguém estiver logado."""
    return session.get("uid")


def precisa_de_login(funcao_da_pagina):
    """"Decorador": coloque @precisa_de_login em cima de uma página"""
    @wraps(funcao_da_pagina)
    def verificar(*args, **kwargs):
        uid = usuario_logado_id()
        existe = uid and banco.buscar_um("SELECT 1 FROM usuarios WHERE id = ?", (uid,))
        if not existe:
            session.pop("uid", None)  # sem apagar uma confirmação de e-mail em andamento
            if session.get("verificar_email_uid"):
                return redirect(url_for("verificar_email"))
            flash("Entre na sua conta para continuar.", "info")
            return redirect(url_for("entrar"))
        return funcao_da_pagina(*args, **kwargs)
    return verificar


def fazer_login(usuario_id: int) -> None:
    """Guarda no cookie quem está logado."""
    session.clear()
    session.permanent = True
    session["uid"] = usuario_id
    jogo.novo_sorteio_ao_entrar(usuario_id)
    banco.salvar()


# --- 4. Usado por todas as páginas ---

LISTRAS_DO_CLIMA = jogo.cores_das_listras_do_clima()


@app.context_processor
def variaveis_para_todas_as_paginas():
    """Tudo que for devolvido aqui pode ser usado em QUALQUER template."""
    eu = None
    uid = usuario_logado_id()
    if uid:
        linha = banco.buscar_um("SELECT xp FROM usuarios WHERE id = ?", (uid,))
        if linha:
            eu = {"xp": linha["xp"], "nivel": dados.nivel_de(linha["xp"]), "pct": jogo.porcentagem_do_nivel(linha["xp"])}
    return {"eu": eu, "pagina": request.endpoint}


@app.template_filter("milhar")
def formatar_milhar(numero) -> str:
    """No template, {{ 1500|milhar }} vira 1.500"""
    return f"{numero:,}".replace(",", ".")


# --- 5. Páginas ---

# ---------- Início ----------
@app.get("/")
def inicio():
    return render_template("inicio.html", listras=LISTRAS_DO_CLIMA)


# ---------- Entrar ----------

@app.route("/entrar", methods=["GET", "POST"])
def entrar():
    if usuario_logado_id():
        return redirect(url_for("painel"))

    if request.method == "GET":
        return render_template("entrar.html", modo="entrar", form={})

    usuario = request.form.get("usuario", "").strip().lower()
    senha = request.form.get("senha", "")

    conta = banco.buscar_um(
        "SELECT * FROM usuarios WHERE usuario = ?",
        (usuario,)
    )

 
    if conta is None or not check_password_hash(conta["senha_hash"], senha):
        log.info("Tentativa de login falhou para o usuário '%s'", usuario)

        return render_template(
            "entrar.html",
            modo="entrar",
            form=request.form,
            erro="Usuário ou senha incorretos."
        )

    if conta["email"] and not conta["email_verificado"]:
        session["verificar_email_uid"] = conta["id"]

        flash(
            "Sua conta ainda não foi confirmada. Envie um novo código para seu e-mail.",
            "warning"
        )

        return redirect(url_for("verificar_email"))

    fazer_login(conta["id"])
    log.info("Login: %s", usuario)


    flash(f"Que bom te ver, {conta['nome']}!", "info")
    return redirect(url_for("missoes"))


# ---------- Criar conta ----------
def validar_cadastro(usuario: str, senha: str):
    if not re.fullmatch(r"[a-z0-9_.]{3,20}", usuario):
        return "O usuário deve ter de 3 a 20 letras, números, _ ou ponto (sem espaços)."

    if len(senha) < 4:
        return "A senha precisa ter pelo menos 4 caracteres."

    return None


def validar_email(email: str):
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return "Digite um endereço de e-mail válido."

    return None


# ---------- Cadastro ----------
@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if usuario_logado_id():
        return redirect(url_for("painel"))

    if request.method == "GET":
        return render_template("entrar.html", modo="cadastro", form={})

    usuario = request.form.get("usuario", "").strip().lower()
    nome = request.form.get("nome", "").strip()[:20] or usuario
    senha = request.form.get("senha", "")
    email = request.form.get("email", "").strip().lower()

    # Valida usuário e senha
    erro = validar_cadastro(usuario, senha)
    if erro:
        return render_template(
            "entrar.html", modo="cadastro",
            form=request.form, erro=erro
        )

    # Valida e-mail
    erro = validar_email(email)
    if erro:
        return render_template(
            "entrar.html", modo="cadastro",
            form=request.form, erro=erro
        )

    # Verifica duplicidade
    usuario_existente = banco.buscar_um(
        "SELECT id FROM usuarios WHERE usuario = ?", (usuario,)
    )
    if usuario_existente:
        return render_template(
            "entrar.html", modo="cadastro",
            form=request.form, erro="Esse usuário já existe. Escolha outro."
        )

    email_existente = banco.buscar_um(
        "SELECT id FROM usuarios WHERE email = ?", (email,)
    )
    if email_existente:
        return render_template(
            "entrar.html", modo="cadastro",
            form=request.form, erro="Esse e-mail já está cadastrado."
        )

    try:
        # Cria a conta
        cursor = banco.executar(
            """
            INSERT INTO usuarios
            (usuario, nome, senha_hash, criado_em, email)
            VALUES (?, ?, ?, ?, ?)
            """,
            (usuario, nome, generate_password_hash(senha), jogo.agora(), email)
        )

        usuario_id = cursor.lastrowid

        # Gera um código de 6 dígitos
        codigo = f"{secrets.randbelow(1000000):06d}"

        # Define validade de 10 minutos
        agora = datetime.now(timezone.utc)
        expiracao = agora + timedelta(minutes=10)

        # Salva o código protegido no banco
        banco.executar(
            """
            UPDATE usuarios
            SET codigo_verificacao_hash = ?,
                codigo_expira_em = ?,
                tentativas_codigo = 0,
                ultimo_envio_codigo = ?
            WHERE id = ?
            """,
            (
                generate_password_hash(codigo),
                expiracao.isoformat(),
                agora.isoformat(),
                usuario_id
            )
        )

        banco.salvar()

    except sqlite3.IntegrityError:
        return render_template(
            "entrar.html", modo="cadastro",
            form=request.form,
            erro="Esse usuário ou e-mail já está cadastrado."
        )

    



    # Envia o código por e-mail
    try:
        enviar_codigo_email(email, codigo)

    except Exception:
        log.exception("Erro ao enviar código de verificação para %s", email)
        # o código aparece só no terminal (print), para o site funcionar mesmo sem Gmail
        print(f"\n  >>> Código de verificação para {email}: {codigo}\n", flush=True)
        session["verificar_email_uid"] = usuario_id
        flash(
            "Sua conta foi criada, mas não conseguimos enviar o e-mail. "
            "O código apareceu no terminal do site.",
            "warning"
        )
        return redirect(url_for("verificar_email"))

    log.info("Nova conta criada: %s", usuario)

    session["verificar_email_uid"] = usuario_id

    flash(
        "Conta criada! Enviamos um código de confirmação para seu e-mail.",
        "info"
    )

    return redirect(url_for("verificar_email"))




# ---------- Verificar e-mail ----------
@app.route("/verificar-email", methods=["GET", "POST"])
def verificar_email():
    usuario_id = session.get("verificar_email_uid")

    if not usuario_id:
        flash("Faça seu cadastro para verificar um e-mail.", "info")
        return redirect(url_for("cadastro"))

    conta = banco.buscar_um(
        "SELECT * FROM usuarios WHERE id = ?",
        (usuario_id,)
    )

    if conta is None:
        session.pop("verificar_email_uid", None)
        return redirect(url_for("cadastro"))

    if conta["email_verificado"]:
        session.pop("verificar_email_uid", None)
        flash("Seu e-mail já está confirmado. Você pode entrar!", "info")
        return redirect(url_for("entrar"))

    if request.method == "GET":
        return render_template("verificar_email.html", erro=None)

    codigo = request.form.get("codigo", "").strip()

    # Verifica se o código possui 6 números
    if not re.fullmatch(r"\d{6}", codigo):
        return render_template(
            "verificar_email.html",
            erro="Digite um código válido de 6 números."
        )

    # Limita a 5 tentativas
    if conta["tentativas_codigo"] >= 5:
        return render_template(
            "verificar_email.html",
            erro="Você atingiu o limite de tentativas. Será necessário solicitar outro código."
        )

    # Verifica se existe um código salvo
    if not conta["codigo_verificacao_hash"] or not conta["codigo_expira_em"]:
        return render_template(
            "verificar_email.html",
            erro="Não existe um código válido. Será necessário solicitar outro."
        )

    # Verifica se o código expirou
    expiracao = datetime.fromisoformat(conta["codigo_expira_em"])

    if datetime.now(timezone.utc) > expiracao:
        return render_template(
            "verificar_email.html",
            erro="Seu código expirou. Será necessário solicitar outro código."
        )

    # Confere se o código está correto
    if not check_password_hash(
        conta["codigo_verificacao_hash"], codigo
    ):
        banco.executar(
            """
            UPDATE usuarios
            SET tentativas_codigo = tentativas_codigo + 1
            WHERE id = ?
            """,
            (usuario_id,)
        )
        banco.salvar()

        return render_template(
            "verificar_email.html",
            erro="Código incorreto. Confira seu e-mail e tente novamente."
        )

    # Código correto: confirma o e-mail
    banco.executar(
        """
        UPDATE usuarios
        SET email_verificado = 1,
            codigo_verificacao_hash = NULL,
            codigo_expira_em = NULL,
            tentativas_codigo = 0
        WHERE id = ?
        """,
        (usuario_id,)
    )
    banco.salvar()

    session.pop("verificar_email_uid", None)

    flash("E-mail confirmado com sucesso! Agora você pode entrar.", "info")
    return redirect(url_for("entrar"))

# ---------- Reenviar código de verificação ----------
@app.post("/reenviar-codigo")
def reenviar_codigo():
    usuario_id = session.get("verificar_email_uid")

    if not usuario_id:
        flash("Entre na sua conta para solicitar um novo código.", "warning")
        return redirect(url_for("entrar"))

    conta = banco.buscar_um(
        "SELECT * FROM usuarios WHERE id = ?",
        (usuario_id,)
    )

    if conta is None:
        session.pop("verificar_email_uid", None)
        return redirect(url_for("entrar"))

    if conta["email_verificado"]:
        session.pop("verificar_email_uid", None)
        flash("Seu e-mail já está confirmado!", "info")
        return redirect(url_for("entrar"))

    # Aguarda 60 segundos entre os envios
    if conta["ultimo_envio_codigo"]:
        ultimo_envio = datetime.fromisoformat(
            conta["ultimo_envio_codigo"]
        )

        tempo_passado = datetime.now(timezone.utc) - ultimo_envio

        if tempo_passado < timedelta(seconds=60):
            flash(
                "Aguarde 60 segundos antes de solicitar outro código.",
                "warning"
            )
            return redirect(url_for("verificar_email"))

    # Gera um novo código
    codigo = f"{secrets.randbelow(1000000):06d}"

    agora = datetime.now(timezone.utc)
    expiracao = agora + timedelta(minutes=10)

    # Envia antes de atualizar o código no banco
    try:
        enviar_codigo_email(conta["email"], codigo)

    except Exception:
        log.exception(
            "Erro ao reenviar código para %s",
            conta["email"]
        )
        # o código aparece só no terminal (print), para o site funcionar mesmo sem Gmail
        print(f"\n  >>> Código de verificação para {conta['email']}: {codigo}\n", flush=True)
        enviado = False
    else:
        enviado = True

    # Salva o novo código
    banco.executar(
        """
        UPDATE usuarios
        SET codigo_verificacao_hash = ?,
            codigo_expira_em = ?,
            tentativas_codigo = 0,
            ultimo_envio_codigo = ?
        WHERE id = ?
        """,
        (
            generate_password_hash(codigo),
            expiracao.isoformat(),
            agora.isoformat(),
            usuario_id
        )
    )

    banco.salvar()

    if enviado:
        flash("Um novo código foi enviado para seu e-mail!", "info")
    else:
        flash("Não conseguimos enviar o e-mail. O novo código apareceu no terminal do site.", "warning")

    return redirect(url_for("verificar_email"))
# ---------- Sair ----------
@app.post("/sair")
def sair():
    session.clear()
    flash("Você saiu da conta.", "info")
    return redirect(url_for("inicio"))


# ---------- Calculadora ambiental ----------
@app.route("/calculadora", methods=["GET", "POST"])
@precisa_de_login
def calculadora():
    uid = usuario_logado_id()
    marcadas = []

    if request.method == "POST":
        marcadas = [request.form.get(f"c{i}") for i in range(len(dados.CALCULADORA))]
        faltando = [m for m in marcadas if m not in ("0", "1", "2")]

        if faltando:
            flash(f"Faltam {len(faltando)} pergunta(s) para responder.", "erro")
        else:
            jogo.salvar_calculadora(uid, [int(m) for m in marcadas])
            banco.salvar()
            return redirect(url_for("calculadora") + "#resultado")

    resumo = jogo.resumo_do_usuario(uid)
    if not marcadas and resumo["calculadora"]:
        marcadas = [str(r) for r in resumo["calculadora"]["respostas"]]

    return render_template("calculadora.html", e=resumo, perguntas=dados.CALCULADORA, marcadas=marcadas)


# ---------- Missões do dia ----------
@app.get("/missoes")
@precisa_de_login
def missoes():
    return render_template("missoes.html", e=jogo.resumo_do_usuario(usuario_logado_id()))


@app.post("/missoes/<missao_id>")
@precisa_de_login
def marcar_missao(missao_id):
    ids_de_hoje = [m["id"] for m in jogo.missoes_de_hoje(usuario_logado_id())]
    if missao_id not in ids_de_hoje:
        log.warning("Tentaram marcar uma missão que não é de hoje: %s", missao_id)
        flash("Essa missão não é de hoje.", "erro")
        return redirect(url_for("missoes"))

    jogo.marcar_ou_desmarcar_missao(usuario_logado_id(), missao_id)
    banco.salvar()
    return redirect(url_for("missoes") + "#m-" + missao_id)


# ---------- Quiz ----------
# A rodada do quiz fica na sessão: perguntas sorteadas, posição, acertos, XP e resposta atual.

def comecar_rodada_do_quiz() -> None:
    session["quiz"] = {"ids": random.sample(range(len(dados.PERGUNTAS)), 5), "i": 0, "ok": 0, "xp": 0, "resp": None}


@app.get("/quiz")
@precisa_de_login
def quiz():
    if "quiz" not in session:
        comecar_rodada_do_quiz()
    rodada = session["quiz"]
    terminou = rodada["i"] >= len(rodada["ids"])
    pergunta = None if terminou else dados.PERGUNTAS[rodada["ids"][rodada["i"]]]
    return render_template("quiz.html", q=rodada, p=pergunta, fim=terminou, total=len(rodada["ids"]))


@app.post("/quiz/responder")
@precisa_de_login
def quiz_responder():
    rodada = session.get("quiz")
    if not rodada or rodada["i"] >= len(rodada["ids"]) or rodada["resp"] is not None:
        return redirect(url_for("quiz"))

    try:
        resposta = int(request.form.get("resposta", ""))
    except ValueError:
        log.warning("Resposta do quiz inválida: %r", request.form.get("resposta"))
        return redirect(url_for("quiz"))

    pergunta_id = rodada["ids"][rodada["i"]]
    acertou, ganhou_xp = jogo.registrar_resposta_do_quiz(usuario_logado_id(), pergunta_id, resposta)
    banco.salvar()

    rodada["resp"] = resposta
    if acertou:
        rodada["ok"] += 1
    if ganhou_xp:
        rodada["xp"] += dados.XP_QUIZ
    session["quiz"] = rodada
    return redirect(url_for("quiz"))


@app.post("/quiz/proxima")
@precisa_de_login
def quiz_proxima():
    rodada = session.get("quiz")
    if rodada and rodada["resp"] is not None:
        rodada["i"] += 1
        rodada["resp"] = None
        session["quiz"] = rodada
    return redirect(url_for("quiz"))


@app.post("/quiz/nova")
@precisa_de_login
def quiz_nova():
    comecar_rodada_do_quiz()
    return redirect(url_for("quiz"))


# ---------- Meu painel ----------
@app.get("/painel")
@precisa_de_login
def painel():
    return render_template("painel.html", e=jogo.resumo_do_usuario(usuario_logado_id()),
                           niveis=dados.NIVEIS, todas=dados.CONQUISTAS)


@app.post("/painel/nome")
@precisa_de_login
def mudar_nome():
    nome = request.form.get("nome", "").strip()[:20]
    if not nome:
        flash("Digite um nome.", "erro")
    else:
        banco.executar("UPDATE usuarios SET nome = ? WHERE id = ?", (nome, usuario_logado_id()))
        banco.salvar()
        flash("Nome atualizado.", "info")
    return redirect(url_for("painel"))


@app.post("/painel/zerar")
@precisa_de_login
def zerar():
    jogo.zerar_progresso(usuario_logado_id())
    banco.salvar()
    session.pop("quiz", None)
    flash("Progresso zerado.", "info")
    return redirect(url_for("painel"))


@app.post("/painel/excluir")
@precisa_de_login
def excluir_conta():
    """Apaga a conta e todo o progresso dela."""
    uid = usuario_logado_id()
    conta = banco.buscar_um("SELECT usuario FROM usuarios WHERE id = ?", (uid,))
    banco.executar("DELETE FROM usuarios WHERE id = ?", (uid,))
    banco.salvar()
    session.clear()
    log.info("Conta excluída: %s", conta["usuario"])
    flash("Sua conta foi excluída.", "info")
    return redirect(url_for("inicio"))


# ---------- Ranking ----------
@app.get("/ranking")
@precisa_de_login
def ver_ranking():
    tipo = "geral" if request.args.get("tipo") == "geral" else "semanal"
    lista = jogo.ranking(tipo, usuario_logado_id())
    return render_template("ranking.html", tipo=tipo, podio=lista[:3], resto=lista[3:50], total=len(lista))


# ---------- Erros registrados ----------
@app.get("/erros")
def ver_erros():
    """Mostra as últimas linhas do arquivo erros.log no navegador."""
    if ARQUIVO_DE_ERROS.exists():
        linhas = ARQUIVO_DE_ERROS.read_text(encoding="utf-8").splitlines()[-80:]
    else:
        linhas = []
    return render_template("erros.html", linhas=list(reversed(linhas)))


# --- 6. Ligar o site ---

banco.criar_tabelas()

if __name__ == "__main__":
    print("\n  EcoLife rodando! Abra no navegador:  http://127.0.0.1:5000")
    print("  Erros aparecem aqui no terminal e no arquivo erros.log\n")
    app.run(debug=MODO_DESENVOLVIMENTO)
