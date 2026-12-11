#!/usr/bin/env python3
"""Quão sustentável é você? Quiz de terminal, sem dependências externas."""

# Cada pergunta: categoria, texto, opções (texto, pontos de 0 a 3) e dica.
PERGUNTAS = [
    {"cat": "Transporte",
     "texto": "Quantas vezes por semana você anda de carro sozinho?",
     "opcoes": [("Nunca ou quase nunca", 3), ("1 a 2 vezes", 2),
                ("3 a 5 vezes", 1), ("Todo dia", 0)],
     "dica": "Divida caronas, use ônibus, metrô ou bicicleta em alguns dias. "
             "Trocar só 2 viagens por semana já faz diferença."},
    {"cat": "Alimentação",
     "texto": "Com que frequência você come carne?",
     "opcoes": [("Raramente ou nunca", 3), ("1 a 3 vezes por semana", 2),
                ("Quase todo dia", 1), ("Em todas as refeições", 0)],
     "dica": "Experimente a “segunda sem carne” e aumente feijão, lentilha, "
             "ovos e legumes. A pecuária emite muitos gases do efeito estufa."},
    {"cat": "Água",
     "texto": "Quanto tempo dura o seu banho?",
     "opcoes": [("Até 5 minutos", 3), ("5 a 10 minutos", 2),
                ("10 a 15 minutos", 1), ("Mais de 15 minutos", 0)],
     "dica": "Feche o registro enquanto se ensaboa e use um cronômetro de "
             "5 minutos. Você economiza água e energia do chuveiro."},
    {"cat": "Lixo",
     "texto": "Você separa o lixo reciclável?",
     "opcoes": [("Sempre", 3), ("Às vezes", 2), ("Raramente", 1), ("Nunca", 0)],
     "dica": "Comece com dois sacos: recicláveis (papel, plástico, vidro, "
             "metal) e o resto. Procure o ponto de coleta seletiva mais perto."},
    {"cat": "Consumo",
     "texto": "Você leva sacola reutilizável ou garrafa própria?",
     "opcoes": [("Sempre", 3), ("Na maioria das vezes", 2),
                ("Raramente", 1), ("Nunca", 0)],
     "dica": "Deixe uma sacola dobrada na bolsa ou mochila e use uma garrafa "
             "reutilizável. Plástico descartável é o primeiro a cortar."},
    {"cat": "Energia",
     "texto": "Você apaga luzes e desliga aparelhos que não está usando?",
     "opcoes": [("Sempre", 3), ("Quase sempre", 2),
                ("Às vezes", 1), ("Quase nunca", 0)],
     "dica": "Tire da tomada o que fica em stand-by, troque lâmpadas por LED "
             "e use o ar-condicionado em 23 °C ou mais."},
    {"cat": "Desperdício",
     "texto": "Quanta comida você joga fora?",
     "opcoes": [("Quase nada", 3), ("Um pouco por semana", 2),
                ("Bastante", 1), ("Muita", 0)],
     "dica": "Planeje as compras com lista, guarde sobras em potes e use "
             "cascas e talos em receitas."},
    {"cat": "Roupas",
     "texto": "Com que frequência você compra roupas novas?",
     "opcoes": [("Raramente, uso até acabar", 3), ("Algumas vezes por ano", 2),
                ("Todo mês", 1), ("Toda semana", 0)],
     "dica": "Antes de comprar, pergunte: vou usar 30 vezes? Brechós, trocas "
             "entre amigos e consertos reduzem muito o impacto."},
]


def perguntar(numero, total, p):
    """Mostra uma pergunta e devolve os pontos da opção escolhida."""
    print(f"\nPergunta {numero} de {total}")
    print(p["texto"])
    for i, (texto, _) in enumerate(p["opcoes"], start=1):
        print(f"  {i}) {texto}")
    while True:
        resposta = input("Sua resposta: ").strip()
        if resposta.isdigit() and 1 <= int(resposta) <= len(p["opcoes"]):
            return p["opcoes"][int(resposta) - 1][1]
        print(f"Digite um número de 1 a {len(p['opcoes'])}.")


def classificar(pct):
    if pct >= 80:
        return "Referência verde", "Seus hábitos já são muito bons. Inspire quem está perto!"
    if pct >= 60:
        return "No caminho certo", "Você já faz muita coisa certa. Alguns ajustes e chega lá."
    if pct >= 35:
        return "Dá para melhorar", "Pequenas mudanças de rotina reduzem bastante o seu impacto."
    return "Hora de mudar", "Muita gente começa daqui. Escolha uma dica e comece por ela."


def barra(pct, largura=20):
    cheio = round(pct / 100 * largura)
    return "█" * cheio + "░" * (largura - cheio)


def mostrar_resultado(pontos):
    maximo = len(PERGUNTAS) * 3
    pct = round(sum(pontos) / maximo * 100)
    nivel, mensagem = classificar(pct)

    print("\n" + "=" * 44)
    print(f"Sua pontuação: {pct}/100  -  {nivel}")
    print(mensagem)
    print("=" * 44)

    print("\nResultado por categoria:")
    for p, pts in zip(PERGUNTAS, pontos):
        print(f"  {p['cat']:<12} {barra(pts / 3 * 100)} {round(pts / 3 * 100):>3}%")

    # Dicas: só onde não tirou nota máxima, das piores para as melhores (até 4).
    fracas = sorted(
        (i for i, pts in enumerate(pontos) if pts < 3),
        key=lambda i: pontos[i],
    )[:4]

    print("\nDicas para você melhorar:")
    if not fracas:
        print("  Nota máxima em tudo! Continue assim e compartilhe o teste.")
    for i in fracas:
        print(f"\n  [{PERGUNTAS[i]['cat']}]")
        print(f"  {PERGUNTAS[i]['dica']}")


def main():
    print("Quão sustentável é você?")
    print("Responda 8 perguntas rápidas sobre o seu dia a dia.")
    while True:
        pontos = [perguntar(n, len(PERGUNTAS), p)
                  for n, p in enumerate(PERGUNTAS, start=1)]
        mostrar_resultado(pontos)
        if input("\nRefazer o teste? (s/n): ").strip().lower() != "s":
            print("Obrigado por participar!")
            break


if __name__ == "__main__":
    main()
