# EcoLife — Plataforma de conscientização ambiental (Python + Flask + SQLite, sem JavaScript)

Site gamificado que incentiva hábitos sustentáveis com calculadora ambiental,
missões diárias, quiz, XP, níveis, conquistas e ranking entre os alunos.

## Como rodar

1. Instale o Python 3.10 ou mais novo.
2. Abra esta pasta no VS Code e, no terminal, rode:

```
python -m pip install -r requirements.txt
python app.py
```

3. Abra **http://127.0.0.1:5000** no navegador.
4. Clique em **Entrar → Criar conta**.

> Para o ranking não começar vazio na apresentação, rode `python criar_exemplos.py`.
> Ele cria 7 alunos de exemplo (senha `1234`). Para removê-los: `python criar_exemplos.py --apagar`.

### Para a turma toda jogar junto (mesma rede Wi-Fi)

Troque a última linha do `app.py` por `app.run(host="0.0.0.0", debug=False)`, rode de novo
e passe para os colegas o endereço `http://IP-DO-SEU-PC:5000`. Para descobrir o IP no Windows, rode `ipconfig`.

## Estrutura

| Arquivo | O que faz |
|---|---|
| `app.py` | Liga o site, login e as páginas (rotas). Também registra os erros |
| `jogo.py` | Regras do jogo: XP, níveis, missões, sequência, conquistas e ranking |
| `banco.py` | Banco de dados SQLite: tabelas e funções para ler e gravar |
| `dados.py` | Conteúdo do jogo: níveis, missões, perguntas, calculadora, conquistas. **Edite aqui para mudar o jogo** |
| `templates/` | Páginas HTML (Jinja) geradas pelo Python |
| `static/style.css` | Visual do site (CSS) |
| `criar_exemplos.py` | Cria alunos de exemplo para o ranking |
| `ecolife.db` | Banco de dados, criado sozinho na 1ª execução |
| `chave_secreta.txt` | Protege o login. É criado sozinho. Não envie para o GitHub |
| `erros.log` | Erros e avisos do site, criado sozinho |
| `static/cachoeira.jpg` | Foto do início |

## Regras de pontuação

| Atividade | XP |
|---|---|
| Fazer a calculadora ambiental pela primeira vez | +50 |
| Completar uma missão diária | +15 a +40 |
| Acertar uma pergunta do quiz (1ª vez) | +10 |
| Completar todas as missões do dia | +50 |
| Manter uma sequência de 7 dias | +100 |

Níveis: 🌱 0 · 🌿 250 · 🌳 500 · 🌎 1.000 · 🏆 2.500 XP.

O site não usa JavaScript: cada botão é um formulário que o Flask processa e responde
com a página atualizada. As senhas são guardadas com hash (werkzeug).

## Onde ver os erros

1. **No terminal** onde você rodou `python app.py`: aparece tudo, inclusive logins e avisos.
2. **No arquivo `erros.log`**, na pasta do projeto: só avisos e erros, com data e hora.
3. **No navegador**, em http://127.0.0.1:5000/erros (tem link no rodapé do site).

No começo do `app.py` existe a linha `MODO_DESENVOLVIMENTO = True`:
- `True`: quando o código quebra, o Flask mostra no navegador o erro completo, com a linha do código.
- `False`: mostra uma página amigável com o tipo do erro (bom para a apresentação).
