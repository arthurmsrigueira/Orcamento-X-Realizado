from decimal import Decimal, InvalidOperation

import csv #traz o módulo de CSV que já vem com o Python.

with open("orcamento.csv", encoding="utf-8", newline="") as arquivo:
    leitor = csv.DictReader(arquivo, delimiter=";")

    for linha in leitor:
        print(linha)

print("\nDespesas")

with open("despesas.csv", encoding="utf-8", newline="") as arquivo:
    leitor = csv.DictReader(arquivo, delimiter=";")
    ids_aceitos = set()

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
        print(id_despesa, setor, mes, valor)

        ids_aceitos.add(id_despesa)
        
