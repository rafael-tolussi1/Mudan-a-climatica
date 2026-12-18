"""
dados.py - Conteúdo do jogo: níveis, missões, perguntas do quiz,
calculadora ambiental e conquistas.

Para mudar o jogo (novas missões, perguntas, XP), edite só este arquivo.
"""

from __future__ import annotations

import random

NIVEIS = [
    {"n": 1, "nome": "Iniciante Ambiental", "xp": 0, "e": "🌱"},
    {"n": 2, "nome": "Aprendiz Sustentável", "xp": 250, "e": "🌿"},
    {"n": 3, "nome": "Protetor da Natureza", "xp": 500, "e": "🌳"},
    {"n": 4, "nome": "Guardião do Planeta", "xp": 1000, "e": "🌎"},
    {"n": 5, "nome": "Herói Ambiental", "xp": 2500, "e": "🏆"},
]

# Recompensas (tabela "Sistema de pontuação" do projeto)
XP_CALCULADORA = 50
XP_QUIZ = 10
XP_DIA_COMPLETO = 50
XP_SEQUENCIA_7 = 100
MISSOES_POR_DIA = 5

MISSOES = [
    {"id": "agua", "t": "Economize água", "d": "Tome um banho de até 5 minutos.", "xp": 20},
    {"id": "recicla", "t": "Recicle seu lixo", "d": "Separe os materiais recicláveis.", "xp": 30},
    {"id": "luz", "t": "Economize energia", "d": "Apague as luzes desnecessárias.", "xp": 15},
    {"id": "plastico", "t": "Evite plástico", "d": "Utilize uma garrafa reutilizável.", "xp": 25},
    {"id": "bike", "t": "Transporte sustentável", "d": "Faça um trajeto a pé ou de bicicleta.", "xp": 40},
    {"id": "torneira", "t": "Feche a torneira", "d": "Deixe a torneira fechada enquanto escova os dentes.", "xp": 15},
    {"id": "tomada", "t": "Tire da tomada", "d": "Desligue carregadores e aparelhos em stand-by.", "xp": 15},
    {"id": "comida", "t": "Prato limpo", "d": "Sirva só o que vai comer e não jogue comida fora.", "xp": 25},
    {"id": "sacola", "t": "Sacola retornável", "d": "Leve sua própria sacola às compras.", "xp": 20},
    {"id": "carne", "t": "Refeição verde", "d": "Faça uma refeição sem carne hoje.", "xp": 30},
    {"id": "onibus", "t": "Vá de coletivo", "d": "Troque uma carona de carro por ônibus, metrô ou trem.", "xp": 35},
    {"id": "ensina", "t": "Espalhe a ideia", "d": "Ensine um hábito sustentável a alguém.", "xp": 25},
    {"id": "planta", "t": "Cuide do verde", "d": "Regue ou plante uma muda.", "xp": 20},
    {"id": "oleo", "t": "Óleo no lugar certo", "d": "Guarde o óleo de cozinha usado numa garrafa para descarte.", "xp": 20},
    {"id": "local", "t": "Compre da estação", "d": "Escolha frutas ou verduras da época e da região.", "xp": 20},
]
MISSAO_POR_ID = {m["id"]: m for m in MISSOES}


def missoes_do_dia(dia: str) -> list[dict]:
    """As mesmas 5 missões para todos os usuários no mesmo dia."""
    return random.Random("ecolife-" + dia).sample(MISSOES, MISSOES_POR_DIA)


PERGUNTAS = [
    {"q": "Qual é uma das principais causas do aquecimento global?",
     "a": ["A reciclagem", "A queima de combustíveis fósseis", "A utilização de energia solar", "O plantio de árvores"], "c": 1,
     "e": "Queimar petróleo, carvão e gás natural libera CO₂, o gás que mais contribui para o efeito estufa causado pelo ser humano."},
    {"q": "Qual gás de efeito estufa é o mais emitido pelas atividades humanas?",
     "a": ["Oxigênio", "Hélio", "Dióxido de carbono (CO₂)", "Nitrogênio"], "c": 2,
     "e": "O CO₂ vem principalmente da queima de combustíveis fósseis e do desmatamento. Oxigênio e nitrogênio não retêm calor como os gases de efeito estufa."},
    {"q": "O que é o efeito estufa?",
     "a": ["Um fenômeno natural que mantém a Terra aquecida", "Uma doença das plantas", "Um tipo de poluição sonora", "Um buraco na camada de ozônio"], "c": 0,
     "e": "Sem o efeito estufa a Terra seria gelada demais para a vida. O problema é que as atividades humanas estão intensificando esse efeito."},
    {"q": "Qual destas fontes de energia é renovável?",
     "a": ["Carvão mineral", "Petróleo", "Gás natural", "Energia eólica"], "c": 3,
     "e": "A energia eólica vem do vento, que não acaba. Carvão, petróleo e gás são combustíveis fósseis e levaram milhões de anos para se formar."},
    {"q": "Na coleta seletiva, qual é a cor da lixeira para plástico?",
     "a": ["Azul", "Vermelha", "Verde", "Amarela"], "c": 1,
     "e": "Pelo padrão brasileiro (CONAMA 275): azul = papel, vermelho = plástico, verde = vidro, amarelo = metal e marrom = orgânico."},
    {"q": "Qual é o melhor destino para restos de frutas e verduras?",
     "a": ["Compostagem", "Jogar no rio", "Queimar no quintal", "Misturar com o reciclável"], "c": 0,
     "e": "A compostagem transforma resíduos orgânicos em adubo. No lixão ou aterro, eles se decompõem sem oxigênio e liberam metano, um gás de efeito estufa potente."},
    {"q": "Qual é a meta principal do Acordo de Paris?",
     "a": ["Acabar com todos os carros até 2030", "Limitar o aquecimento bem abaixo de 2 °C, buscando 1,5 °C", "Proibir o uso de plástico", "Plantar uma árvore por habitante"], "c": 1,
     "e": "Assinado em 2015, o Acordo de Paris reúne quase todos os países para manter o aquecimento global bem abaixo de 2 °C e tentar não passar de 1,5 °C."},
    {"q": "Qual é hoje a maior fonte de emissões de gases de efeito estufa do Brasil?",
     "a": ["Fábricas de roupas", "Mudança no uso da terra, como o desmatamento", "Aviões", "Aparelhos de ar-condicionado"], "c": 1,
     "e": "No Brasil, ao contrário de muitos países, o desmatamento e a mudança no uso da terra são a maior fonte de emissões, segundo o SEEG (Observatório do Clima)."},
    {"q": "Quanto tempo uma garrafa plástica pode levar para se decompor na natureza?",
     "a": ["1 semana", "1 ano", "10 anos", "Centenas de anos"], "c": 3,
     "e": "O plástico pode levar centenas de anos para se degradar e vai se quebrando em microplásticos, que chegam aos rios, mares e animais."},
    {"q": "Qual é uma consequência do aquecimento global?",
     "a": ["Elevação do nível do mar", "Dias com 30 horas", "Fim das estações do ano", "Aumento da camada de ozônio"], "c": 0,
     "e": "O gelo das geleiras e dos polos derrete e a água do mar se expande ao esquentar. Juntos, esses efeitos elevam o nível do mar e ameaçam cidades costeiras."},
    {"q": "A maior parte da eletricidade do Brasil vem de fontes…",
     "a": ["Nucleares", "A carvão", "Renováveis, principalmente hidrelétricas", "A diesel"], "c": 2,
     "e": "A matriz elétrica brasileira é majoritariamente renovável, com hidrelétricas, eólicas e solar. Mesmo assim, economizar energia evita o uso de usinas térmicas, que poluem mais."},
    {"q": "Por que a Floresta Amazônica é importante para o clima?",
     "a": ["Porque produz petróleo", "Porque guarda muito carbono e ajuda a formar chuvas", "Porque é muito fria", "Porque não tem animais"], "c": 1,
     "e": "A Amazônia armazena enormes quantidades de carbono nas árvores e no solo e espalha umidade que vira chuva em várias regiões do Brasil."},
    {"q": "O que fazer com o óleo de cozinha usado?",
     "a": ["Jogar na pia", "Jogar no vaso sanitário", "Guardar numa garrafa e levar a um ponto de coleta", "Jogar na terra do jardim"], "c": 2,
     "e": "Óleo na pia entope canos e contamina a água. Em pontos de coleta, ele pode virar sabão ou biodiesel."},
    {"q": "Qual meio de transporte emite menos CO₂ por pessoa em trajetos curtos?",
     "a": ["Carro com uma pessoa", "Moto", "Bicicleta ou caminhada", "Táxi"], "c": 2,
     "e": "Andar a pé ou de bicicleta não emite nada e ainda faz bem à saúde. Para trajetos longos, o transporte coletivo leva muita gente com menos emissão por pessoa."},
]

# Cada resposta vale 0 (melhor), 1 ou 2 (pior). Nota final de 0 a 100.
CALCULADORA = [
    {"q": "Quanto tempo você demora no banho?", "o": ["Até 5 minutos", "Entre 5 e 15 minutos", "Mais de 15 minutos"],
     "dica": ("Banho mais curto", "Tente ficar em até 5 minutos: dá para economizar dezenas de litros de água por banho.")},
    {"q": "Qual meio de transporte você mais utiliza?", "o": ["Bicicleta ou caminhada", "Transporte coletivo", "Carro individual"],
     "dica": ("Repense o transporte", "Troque alguns trajetos de carro por ônibus, bicicleta ou caminhada, ou combine caronas.")},
    {"q": "Você separa o lixo reciclável?", "o": ["Sempre", "Às vezes", "Nunca"],
     "dica": ("Comece a separar o lixo", "Separe papel, plástico, metal e vidro do lixo orgânico. Limpo e seco, ele pode ser reciclado.")},
    {"q": "Você desperdiça alimentos?", "o": ["Raramente", "Às vezes", "Frequentemente"],
     "dica": ("Menos comida no lixo", "Planeje as compras, sirva porções menores e aproveite as sobras em outras receitas.")},
    {"q": "Você desliga aparelhos que não utiliza?", "o": ["Sempre", "Às vezes", "Nunca"],
     "dica": ("Desligue o que não usa", "Apague as luzes ao sair e tire carregadores e aparelhos em stand-by da tomada.")},
    {"q": "Você leva sacola reutilizável ao fazer compras?", "o": ["Sempre", "Às vezes", "Nunca, uso sacolas plásticas"],
     "dica": ("Adote a sacola retornável", "Deixe uma sacola dobrada na bolsa ou no carro. Sacolas plásticas levam centenas de anos para se decompor.")},
    {"q": "Com que frequência você come carne vermelha?", "o": ["Poucas vezes por semana ou menos", "Quase todos os dias", "Em praticamente todas as refeições"],
     "dica": ("Reduza a carne vermelha", "Experimente ter um dia da semana sem carne. A pecuária bovina gera muito CO₂ e usa muita água e terra.")},
    {"q": "Você deixa a torneira aberta ao escovar os dentes ou lavar a louça?", "o": ["Nunca, fecho sempre", "Às vezes", "Sim, costumo deixar aberta"],
     "dica": ("Feche a torneira", "Feche enquanto escova os dentes e ensaboa a louça: são dezenas de litros de água poupados por dia.")},
    {"q": "Você compra produtos novos sem precisar (roupas, eletrônicos, objetos)?", "o": ["Raramente, só o necessário", "De vez em quando", "Com frequência"],
     "dica": ("Consuma com consciência", "Antes de comprar, pergunte se precisa mesmo. Prefira consertar, trocar, doar ou comprar usado.")},
    {"q": "Você usa produtos descartáveis (copos, canudos, garrafas plásticas)?", "o": ["Raramente, uso itens reutilizáveis", "Às vezes", "Quase sempre"],
     "dica": ("Troque o descartável pelo reutilizável", "Use garrafa, copo e canudo reutilizáveis. Menos plástico descartado significa menos lixo nos rios e mares.")},
]


def avaliar_calculadora(respostas: list[int]) -> dict:
    maximo = len(CALCULADORA) * 2  # cada pergunta vale no máximo 2 pontos de impacto
    nota = round((maximo - sum(respostas)) / maximo * 100)
    if nota >= 80:
        titulo, texto = "Eco-herói!", "Seus hábitos já ajudam muito o planeta. Continue e inspire outras pessoas."
    elif nota >= 50:
        titulo, texto = "No caminho certo", "Você já faz bastante coisa. Alguns ajustes vão fazer uma grande diferença."
    else:
        titulo, texto = "Hora de mudar", "Tudo bem! Comece por uma das dicas abaixo e use as missões diárias para criar o hábito."
    piores = sorted(((v, CALCULADORA[i]["dica"]) for i, v in enumerate(respostas) if v > 0), key=lambda x: -x[0])
    dicas = [list(d) for _, d in piores] or [["Nada a melhorar aqui!", "Que tal ensinar esses hábitos a alguém da sua família?"]]
    return {"nota": nota, "titulo": titulo, "texto": texto, "dicas": dicas}


# Conquistas: a regra de cada uma fica em app.py (função checar_conquistas)
CONQUISTAS = [
    {"id": "calc", "e": "🧮", "t": "Primeiro passo", "d": "Fez a calculadora"},
    {"id": "agua", "e": "💧", "t": "Amigo da água", "d": "3 missões de água"},
    {"id": "recicla", "e": "♻️", "t": "Reciclador", "d": "Reciclou 3 vezes"},
    {"id": "energia", "e": "💡", "t": "Poupa-energia", "d": "3 missões de energia"},
    {"id": "mob", "e": "🚲", "t": "Mobilidade verde", "d": "3 trajetos sustentáveis"},
    {"id": "dia", "e": "⭐", "t": "Dia perfeito", "d": "Todas as missões de um dia"},
    {"id": "seq", "e": "🔥", "t": "7 dias ativos", "d": "Sequência de 7 dias"},
    {"id": "quiz", "e": "🧠", "t": "Mestre do quiz", "d": "Acertou 10 perguntas"},
]
GRUPOS_CONQUISTA = {"agua": ("agua", "torneira"), "recicla": ("recicla", "oleo"),
                    "energia": ("luz", "tomada"), "mob": ("bike", "onibus")}


def nivel_de(xp: int) -> dict:
    return [n for n in NIVEIS if xp >= n["xp"]][-1]


def proximo_nivel(xp: int) -> dict | None:
    return next((n for n in NIVEIS if xp < n["xp"]), None)
