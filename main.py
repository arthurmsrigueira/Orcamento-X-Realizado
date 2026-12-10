from decimal import Decimal, InvalidOperation

import pymysql
from getpass import getpass

import csv #traz o módulo de CSV que já vem com o Python.

with open("orcamento.csv", encoding="utf-8", newline="") as arquivo:
    leitor = csv.DictReader(arquivo, delimiter=";")

    orcamentos = {}

    for linha in leitor:
        setor = linha["setor"].strip().upper()
        mes = linha["mes"].strip()
        previsto = Decimal(linha["valor_previsto"].replace(",", "."))
        orcamentos[(setor, mes)] = previsto

print("\nDespesas")

with open("despesas.csv", encoding="utf-8", newline="") as arquivo:
    leitor = csv.DictReader(arquivo, delimiter=";")
    ids_aceitos = set()
    totais = {}

    despesas_validas = []

    for linha in leitor:
        id_despesa = linha["id"]

        if id_despesa in ids_aceitos:
            print("Despesa duplicada:", id_despesa)
            continue
        texto = linha["valor"].replace(",", ".")
                
        try:
            valor = Decimal(texto)
        except InvalidOperation:
            print("Valor inválido na despesa", linha["id"])
            continue
        setor = linha["setor"].strip().upper()
        mes = linha["data"][:7]
        chave = (setor, mes)
        total_anterior = totais.get(chave, Decimal("0.00"))
        totais[chave] = total_anterior + valor
        ids_aceitos.add(id_despesa)
                
        dados = (int(id_despesa), linha["data"], setor, valor)
        despesas_validas.append(dados)

print("Despesas prontas para importar:", len(despesas_validas))

senha = getpass("Senha do MySQL: ")

with pymysql.connect(
    host="127.0.0.1",
    port=3306,
    user="root",
    password=senha,
    database="orcamento_realizado",
) as conexao:
    with conexao.cursor() as cursor:
        sql = """
            INSERT INTO despesas (id, data_despesa, setor, valor)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE id = despesas.id
        """
        cursor.executemany(sql, despesas_validas)

        sql_orcamento = """
            INSERT INTO orcamentos (setor, mes, valor_previsto)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE valor_previsto = %s
        """

        for (setor, mes), previsto in orcamentos.items():
            cursor.execute(sql_orcamento, (setor, mes, previsto, previsto))

    conexao.commit()

for chave, previsto in orcamentos.items():
    realizado = totais.get(chave, Decimal("0.00"))
    desvio = realizado - previsto
    print(chave, "Orçado:", previsto, "Realizado:", realizado, "Desvio:", desvio)
        
