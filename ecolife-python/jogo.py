"""Regras do jogo: XP, níveis, missões, sequência, conquistas e ranking."""

from __future__ import annotations

import json
import math
import random
from datetime import date, datetime, timedelta

from flask import flash

import banco
import dados


def hoje() -> str:
    """Data de hoje como texto, ex.: '2026-12-11'."""
    return date.today().isoformat()


def agora() -> str:
    """Data e hora de agora como texto, ex.: '2026-12-11T17:45:00'."""
    return datetime.now().isoformat(timespec="seconds")


# --- XP e níveis ---

def ganhar_xp(usuario_id: int, quantidade: int, motivo: str = "") -> None:
    """Soma XP ao usuário (ou tira, se a quantidade for negativa)."""
    linha = banco.buscar_um("SELECT xp FROM usuarios WHERE id = ?", (usuario_id,))
    xp_antes = linha["xp"]
    xp_depois = max(0, xp_antes + quantidade)

    banco.executar("UPDATE usuarios SET xp = ? WHERE id = ?", (xp_depois, usuario_id))
    banco.executar(
        "INSERT INTO xp_log (usuario_id, dia, xp, motivo, quando) VALUES (?, ?, ?, ?, ?)",
        (usuario_id, hoje(), xp_depois - xp_antes, motivo, agora()),
    )

    if quantidade > 0 and motivo:
        flash(f"+{quantidade} XP · {motivo}", "xp")

    nivel_antes = dados.nivel_de(xp_antes)
    nivel_depois = dados.nivel_de(xp_depois)
    if nivel_depois["n"] > nivel_antes["n"]:
        flash(f"{nivel_depois['e']} Você subiu para o Nível {nivel_depois['n']}: {nivel_depois['nome']}!", "nivel")


def porcentagem_do_nivel(xp: int) -> int:
    """Quanto (de 0 a 100) o usuário já andou dentro do nível atual."""
    nivel = dados.nivel_de(xp)
    proximo = dados.proximo_nivel(xp)
    if proximo is None:
        return 100
    return round((xp - nivel["xp"]) / (proximo["xp"] - nivel["xp"]) * 100)


# --- Missões do dia ---

def sortear_missoes_de_hoje(usuario_id: int) -> None:
    """Sorteia 5 missões novas (entre todas as da lista) e guarda como as de hoje do usuário."""
    banco.executar("DELETE FROM missoes_sorteadas WHERE usuario_id = ? AND dia = ?", (usuario_id, hoje()))
    for missao in random.sample(dados.MISSOES, dados.MISSOES_POR_DIA):
        banco.executar("INSERT INTO missoes_sorteadas VALUES (?, ?, ?)", (usuario_id, hoje(), missao["id"]))


def missoes_de_hoje(usuario_id: int) -> list:
    """As 5 missões de hoje deste usuário. Se ainda não foram sorteadas, sorteia agora."""
    linhas = banco.buscar_todos(
        "SELECT missao FROM missoes_sorteadas WHERE usuario_id = ? AND dia = ? ORDER BY rowid", (usuario_id, hoje())
    )
    if len(linhas) != dados.MISSOES_POR_DIA:
        sortear_missoes_de_hoje(usuario_id)
        banco.salvar()  # sem isso, o sorteio se perde e as missões mudam a cada recarregamento
        linhas = banco.buscar_todos(
            "SELECT missao FROM missoes_sorteadas WHERE usuario_id = ? AND dia = ? ORDER BY rowid", (usuario_id, hoje())
        )
    return [dados.MISSAO_POR_ID[linha["missao"]] for linha in linhas]


def novo_sorteio_ao_entrar(usuario_id: int) -> None:
    """Ao entrar no site, troca as missões de hoje, mas só se o usuário ainda não fez nenhuma
    (assim não dá para ficar trocando até cair só missão fácil depois de começar)."""
    if not missoes_feitas_hoje(usuario_id):
        sortear_missoes_de_hoje(usuario_id)


def missoes_feitas_hoje(usuario_id: int) -> set:
    """Conjunto com os ids das missões que o usuário marcou hoje."""
    linhas = banco.buscar_todos(
        "SELECT missao FROM missoes_feitas WHERE usuario_id = ? AND dia = ?", (usuario_id, hoje())
    )
    return {linha["missao"] for linha in linhas}


def marcar_ou_desmarcar_missao(usuario_id: int, missao_id: str) -> None:
    """Se a missão não estava feita, marca e dá XP."""
    missao = dados.MISSAO_POR_ID[missao_id]
    ja_feita = missao_id in missoes_feitas_hoje(usuario_id)

    if ja_feita:
        banco.executar(
            "DELETE FROM missoes_feitas WHERE usuario_id = ? AND dia = ? AND missao = ?",
            (usuario_id, hoje(), missao_id),
        )
        ganhar_xp(usuario_id, -missao["xp"])
    else:
        banco.executar("INSERT INTO missoes_feitas VALUES (?, ?, ?)", (usuario_id, hoje(), missao_id))
        ganhar_xp(usuario_id, missao["xp"], missao["t"])

    conferir_bonus_do_dia(usuario_id)
    conferir_sequencia(usuario_id)
    conferir_conquistas(usuario_id)


def conferir_bonus_do_dia(usuario_id: int) -> None:
    """Dá +50 XP quando as 5 missões do dia estão feitas (e tira se desmarcar uma)."""
    quantas = len(missoes_feitas_hoje(usuario_id))
    ja_ganhou = banco.buscar_um(
        "SELECT 1 FROM dias_completos WHERE usuario_id = ? AND dia = ?", (usuario_id, hoje())
    )

    if quantas == dados.MISSOES_POR_DIA and not ja_ganhou:
        banco.executar("INSERT INTO dias_completos VALUES (?, ?)", (usuario_id, hoje()))
        ganhar_xp(usuario_id, dados.XP_DIA_COMPLETO, "Todas as missões do dia")

    elif quantas < dados.MISSOES_POR_DIA and ja_ganhou:
        banco.executar("DELETE FROM dias_completos WHERE usuario_id = ? AND dia = ?", (usuario_id, hoje()))
        ganhar_xp(usuario_id, -dados.XP_DIA_COMPLETO)


# --- Sequência de dias ---

def sequencia_de_dias(usuario_id: int) -> int:
    """Quantos dias seguidos o usuário fez pelo menos 1 missão."""
    linhas = banco.buscar_todos("SELECT DISTINCT dia FROM missoes_feitas WHERE usuario_id = ?", (usuario_id,))
    dias_com_missao = {linha["dia"] for linha in linhas}

    dia = date.today()
    if dia.isoformat() not in dias_com_missao:
        dia = dia - timedelta(days=1)

    contador = 0
    while dia.isoformat() in dias_com_missao:
        contador += 1
        dia = dia - timedelta(days=1)
    return contador


def conferir_sequencia(usuario_id: int) -> None:
    """Guarda a melhor sequência e dá +100 XP a cada 7 dias seguidos."""
    seq = sequencia_de_dias(usuario_id)
    banco.executar("UPDATE usuarios SET melhor_seq = MAX(melhor_seq, ?) WHERE id = ?", (seq, usuario_id))

    if seq > 0 and seq % 7 == 0:
        ja_ganhou_hoje = banco.buscar_um(
            "SELECT 1 FROM premios_sequencia WHERE usuario_id = ? AND dia = ?", (usuario_id, hoje())
        )
        if not ja_ganhou_hoje:
            banco.executar("INSERT INTO premios_sequencia VALUES (?, ?)", (usuario_id, hoje()))
            ganhar_xp(usuario_id, dados.XP_SEQUENCIA_7, f"Sequência de {seq} dias")


# --- Conquistas ---

def contar_missoes(usuario_id: int, ids: tuple) -> int:
    """Quantas vezes, no total, o usuário fez alguma das missões da lista."""
    total = 0
    for missao_id in ids:
        linha = banco.buscar_um(
            "SELECT COUNT(*) AS n FROM missoes_feitas WHERE usuario_id = ? AND missao = ?", (usuario_id, missao_id)
        )
        total += linha["n"]
    return total


def ganhou_a_conquista(usuario_id: int, conquista_id: str) -> bool:
    """Diz se o usuário já cumpriu a regra de uma conquista."""
    usuario = banco.buscar_um("SELECT calculadora, melhor_seq FROM usuarios WHERE id = ?", (usuario_id,))

    if conquista_id == "calc":
        return usuario["calculadora"] is not None
    if conquista_id == "dia":
        return banco.buscar_um("SELECT 1 FROM dias_completos WHERE usuario_id = ?", (usuario_id,)) is not None
    if conquista_id == "seq":
        return usuario["melhor_seq"] >= 7
    if conquista_id == "quiz":
        linha = banco.buscar_um("SELECT COUNT(*) AS n FROM quiz_acertos WHERE usuario_id = ?", (usuario_id,))
        return linha["n"] >= 10
    if conquista_id in dados.GRUPOS_CONQUISTA:
        return contar_missoes(usuario_id, dados.GRUPOS_CONQUISTA[conquista_id]) >= 3
    return False


def conferir_conquistas(usuario_id: int) -> None:
    """Desbloqueia as conquistas novas e avisa na tela."""
    linhas = banco.buscar_todos("SELECT conquista FROM conquistas WHERE usuario_id = ?", (usuario_id,))
    ja_tem = {linha["conquista"] for linha in linhas}

    for conquista in dados.CONQUISTAS:
        if conquista["id"] in ja_tem:
            continue
        if ganhou_a_conquista(usuario_id, conquista["id"]):
            banco.executar("INSERT INTO conquistas VALUES (?, ?, ?)", (usuario_id, conquista["id"], agora()))
            flash(f"{conquista['e']} Conquista desbloqueada: {conquista['t']}", "conquista")


# --- Calculadora e quiz ---

def salvar_calculadora(usuario_id: int, respostas: list) -> None:
    """Guarda as respostas. Só a primeira vez vale XP."""
    usuario = banco.buscar_um("SELECT calculadora FROM usuarios WHERE id = ?", (usuario_id,))
    primeira_vez = usuario["calculadora"] is None

    banco.executar("UPDATE usuarios SET calculadora = ? WHERE id = ?", (json.dumps(respostas), usuario_id))
    if primeira_vez:
        ganhar_xp(usuario_id, dados.XP_CALCULADORA, "Calculadora ambiental feita")
    conferir_conquistas(usuario_id)


def registrar_resposta_do_quiz(usuario_id: int, pergunta_id: int, resposta: int) -> tuple:
    """Confere a resposta. Devolve (acertou, ganhou_xp)."""
    acertou = resposta == dados.PERGUNTAS[pergunta_id]["c"]
    ganhou_xp = False

    if acertou:
        ja_acertou_antes = banco.buscar_um(
            "SELECT 1 FROM quiz_acertos WHERE usuario_id = ? AND pergunta = ?", (usuario_id, pergunta_id)
        )
        if not ja_acertou_antes:
            banco.executar("INSERT INTO quiz_acertos VALUES (?, ?)", (usuario_id, pergunta_id))
            ganhar_xp(usuario_id, dados.XP_QUIZ, "Resposta certa no quiz")
            ganhou_xp = True

    conferir_conquistas(usuario_id)
    return acertou, ganhou_xp


# --- Ranking ---

def ranking(tipo: str, usuario_id_logado: int | None) -> list:
    """Lista de jogadores do 1º ao último."""
    if tipo == "geral":
        linhas = banco.buscar_todos("SELECT id, nome, xp AS pontos FROM usuarios")
    else:
        sete_dias_atras = (date.today() - timedelta(days=6)).isoformat()
        linhas = banco.buscar_todos(
            """
            SELECT usuarios.id, usuarios.nome, MAX(0, COALESCE(SUM(xp_log.xp), 0)) AS pontos
            FROM usuarios
            LEFT JOIN xp_log ON xp_log.usuario_id = usuarios.id AND xp_log.dia >= ?
            GROUP BY usuarios.id
            """,
            (sete_dias_atras,),
        )

    linhas = sorted(linhas, key=lambda linha: (-linha["pontos"], linha["nome"].lower()))

    resultado = []
    for posicao, linha in enumerate(linhas, start=1):
        resultado.append({
            "pos": posicao,
            "nome": linha["nome"],
            "xp": linha["pontos"],
            "eu": linha["id"] == usuario_id_logado,
        })
    return resultado


# --- Resumo do usuário ---

DIAS_DA_SEMANA_CURTO = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]
DIAS_DA_SEMANA = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]


def xp_dos_ultimos_7_dias(usuario_id: int) -> list:
    """Lista com 7 itens (de 6 dias atrás até hoje) para o gráfico do painel."""
    semana = []
    for dias_atras in range(6, -1, -1):
        dia = date.today() - timedelta(days=dias_atras)
        linha = banco.buscar_um(
            "SELECT COALESCE(SUM(xp), 0) AS total FROM xp_log WHERE usuario_id = ? AND dia = ?",
            (usuario_id, dia.isoformat()),
        )
        semana.append({
            "rotulo": "Hoje" if dias_atras == 0 else DIAS_DA_SEMANA_CURTO[dia.weekday()],
            "xp": max(0, linha["total"]),
        })

    maior = max([60] + [d["xp"] for d in semana])
    for d in semana:
        d["altura"] = round(d["xp"] / maior * 100)
    return semana


def resumo_do_usuario(usuario_id: int) -> dict:
    """Junta num dicionário tudo que as páginas precisam mostrar sobre o usuário."""
    usuario = banco.buscar_um("SELECT * FROM usuarios WHERE id = ?", (usuario_id,))
    hj = date.today()

    feitas = missoes_feitas_hoje(usuario_id)
    missoes = []
    for missao in missoes_de_hoje(usuario_id):
        missoes.append({**missao, "feito": missao["id"] in feitas})

    calculadora = None
    if usuario["calculadora"]:
        respostas = json.loads(usuario["calculadora"])
        # respostas salvas com outra quantidade de perguntas (versão antiga) pedem para refazer
        if len(respostas) == len(dados.CALCULADORA):
            calculadora = {"respostas": respostas, **dados.avaliar_calculadora(respostas)}

    semana = xp_dos_ultimos_7_dias(usuario_id)
    lista_ranking = ranking("semanal", usuario_id)
    minha_posicao = next((j["pos"] for j in lista_ranking if j["eu"]), None)

    conquistas = [l["conquista"] for l in banco.buscar_todos(
        "SELECT conquista FROM conquistas WHERE usuario_id = ?", (usuario_id,))]
    total_missoes = banco.buscar_um(
        "SELECT COUNT(*) AS n FROM missoes_feitas WHERE usuario_id = ?", (usuario_id,))["n"]
    dia_completo = banco.buscar_um(
        "SELECT 1 FROM dias_completos WHERE usuario_id = ? AND dia = ?", (usuario_id, hoje())) is not None

    return {
        "usuario": usuario["usuario"],
        "nome": usuario["nome"],
        "xp": usuario["xp"],
        "nivel": dados.nivel_de(usuario["xp"]),
        "proximo": dados.proximo_nivel(usuario["xp"]),
        "pct_nivel": porcentagem_do_nivel(usuario["xp"]),
        "data_extenso": f"{DIAS_DA_SEMANA[hj.weekday()]}, {hj.day} de {MESES[hj.month - 1]}",
        "missoes": missoes,
        "n_feitas": len(feitas),
        "dia_completo": dia_completo,
        "xp_hoje": semana[-1]["xp"],
        "sequencia": sequencia_de_dias(usuario_id),
        "total_missoes": total_missoes,
        "semana": semana,
        "conquistas": conquistas,
        "calculadora": calculadora,
        "posicao": minha_posicao,
        "jogadores": len(lista_ranking),
    }


def zerar_progresso(usuario_id: int) -> None:
    """Apaga XP, missões, conquistas... mas mantém a conta."""
    for tabela in ("missoes_feitas", "missoes_sorteadas", "dias_completos", "premios_sequencia", "quiz_acertos", "conquistas", "xp_log"):
        banco.executar(f"DELETE FROM {tabela} WHERE usuario_id = ?", (usuario_id,))
    banco.executar("UPDATE usuarios SET xp = 0, calculadora = NULL, melhor_seq = 0 WHERE id = ?", (usuario_id,))


# --- Listras do clima ---

def cores_das_listras_do_clima() -> list:
    """Uma cor por ano, de 1850 a 2024 (azul = mais frio, vermelho = mais quente)."""
    pontos = [(1850, -.32), (1880, -.3), (1900, -.35), (1910, -.42), (1940, 0), (1950, -.12), (1975, -.05),
              (1985, .12), (1995, .3), (2005, .45), (2015, .7), (2016, .9), (2020, .95), (2023, 1.15), (2024, 1.25)]

    def temperatura(ano):
        for (ano0, t0), (ano1, t1) in zip(pontos, pontos[1:]):
            if ano <= ano1:
                return t0 + (t1 - t0) * (ano - ano0) / (ano1 - ano0)
        return pontos[-1][1]

    azul, branco, vermelho = (8, 48, 107), (247, 247, 247), (103, 0, 13)
    cores = []
    for ano in range(1850, 2025):
        variacao = (math.sin(ano * 12.9898) * 43758.5453) % 1 * .16
        t = max(-1, min(1, (temperatura(ano) + variacao) / .8))
        alvo, forca = (azul, -t) if t < 0 else (vermelho, t)
        r, g, b = (round(br + (a - br) * forca) for a, br in zip(alvo, branco))
        cores.append(f"rgb({r},{g},{b})")
    return cores
