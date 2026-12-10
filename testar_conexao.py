import pymysql
from decimal import Decimal
from getpass import getpass

senha = getpass("Senha do MySQL: ")
with pymysql.connect(
    host="127.0.0.1",
    port=3306,
    user="root",
    password=senha,
    database="orcamento_realizado",
) as conexao:
    with conexao.cursor() as cursor:
        cursor.execute("SELECT DATABASE()")
        resultado = cursor.fetchone()
        print("Banco conectado:", resultado[0])

        sql = """
            INSERT INTO despesas (id, data_despesa, setor, valor)
            VALUES (%s, %s, %s, %s)
        """
        dados = (1, "2026-12-03", "TI", Decimal("2000.00"))
        cursor.execute(sql, dados)

    conexao.commit()