"""
criar_exemplos.py - Cria alguns alunos de exemplo para o ranking não ficar vazio
na hora de apresentar o projeto.

    python criar_exemplos.py          -> cria os exemplos (senha de todos: 1234)
    python criar_exemplos.py --apagar -> remove os exemplos
"""

import random
import sqlite3
import sys
from datetime import date, datetime, timedelta

from werkzeug.security import generate_password_hash

import banco
import dados as D

banco.criar_tabelas()  # cria as tabelas se ainda não existirem

EXEMPLOS = [("gabriel", "Gabriel", 2480), ("mariana", "Mariana", 1960), ("lucas", "Lucas", 1530),
            ("pedro", "Pedro", 990), ("ana", "Ana", 870), ("julia", "Julia", 640), ("rafael", "Rafael", 410)]

con = sqlite3.connect(banco.ARQUIVO_DO_BANCO)
con.execute("PRAGMA foreign_keys = ON")

if "--apagar" in sys.argv:
    con.executemany("DELETE FROM usuarios WHERE usuario = ?", [(u,) for u, _, _ in EXEMPLOS])
    con.commit()
    print("Exemplos removidos.")
    sys.exit()

rnd = random.Random(42)
senha = generate_password_hash("1234")
agora = datetime.now().isoformat(timespec="seconds")
for usuario, nome, xp_total in EXEMPLOS:
    if con.execute("SELECT 1 FROM usuarios WHERE usuario = ?", (usuario,)).fetchone():
        print(f"  {usuario} já existe, pulando")
        continue
    cur = con.execute("INSERT INTO usuarios (usuario, nome, senha_hash, xp, calculadora, criado_em) VALUES (?, ?, ?, 0, ?, ?)",
                      (usuario, nome, senha, "[1, 1, 0, 1, 1, 0, 1, 1, 0, 1]", agora))
    uid, xp, dias = cur.lastrowid, 0, 0
    # missões nos últimos 21 dias até chegar perto do XP total
    for i in range(21, -1, -1):
        dia = (date.today() - timedelta(days=i)).isoformat()
        if rnd.random() < 0.25 or xp >= xp_total * 0.8:
            continue
        for m in D.missoes_do_dia(dia)[: rnd.randint(2, 5)]:
            con.execute("INSERT INTO missoes_feitas VALUES (?, ?, ?)", (uid, dia, m["id"]))
            con.execute("INSERT INTO xp_log (usuario_id, dia, xp, motivo, quando) VALUES (?, ?, ?, ?, ?)",
                        (uid, dia, m["xp"], m["t"], agora))
            xp += m["xp"]
        dias += 1
    resto = max(0, xp_total - xp)  # o resto vem de "quiz e bônus antigos"
    con.execute("INSERT INTO xp_log (usuario_id, dia, xp, motivo, quando) VALUES (?, ?, ?, ?, ?)",
                (uid, (date.today() - timedelta(days=30)).isoformat(), resto, "Pontos anteriores", agora))
    con.execute("UPDATE usuarios SET xp = ? WHERE id = ?", (xp + resto, uid))
    print(f"  {nome:<8} {xp + resto:>5} XP")
con.commit()
print("\nPronto! Todos os exemplos usam a senha 1234.")
