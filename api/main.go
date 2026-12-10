package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"github.com/go-sql-driver/mysql"
	"log"
	"net/http"
	"os"
	"strings"
	"time"
)

func resumo(db *sql.DB, w http.ResponseWriter, r *http.Request) {
	filtros := r.URL.Query()
	setor := strings.ToUpper(strings.TrimSpace(filtros.Get("setor")))
	mes := strings.TrimSpace(filtros.Get("mes"))

	if setor == "" || mes == "" {
		http.Error(w, "Informe setor e mes na URL", http.StatusBadRequest)
		return
	}
	consulta := `
        SELECT
            o.valor_previsto,
            COALESCE(SUM(d.valor), 0.00),
            COALESCE(SUM(d.valor), 0.00) - o.valor_previsto
        FROM orcamentos AS o
        LEFT JOIN despesas AS d
            ON d.setor = o.setor
            AND DATE_FORMAT(d.data_despesa, '%Y-%m') = o.mes
        WHERE o.setor = ? AND o.mes = ?
        GROUP BY o.setor, o.mes, o.valor_previsto
    `

	var orcado, realizado, desvio string

	err := db.QueryRowContext(r.Context(), consulta, setor, mes).
		Scan(&orcado, &realizado, &desvio)

	if err == sql.ErrNoRows {
		http.Error(w, "Orçamento não encontrado para esse setor e mês", http.StatusNotFound)
		return
	}

	if err != nil {
		log.Println("Erro ao consultar o resumo:", err)
		http.Error(w, "Erro ao consultar o resumo", http.StatusInternalServerError)
		return
	}

	w.Header().Set("Content-Type", "application/json")
	dados := map[string]string{
		"setor":     setor,
		"mes":       mes,
		"orcado":    orcado,
		"realizado": realizado,
		"desvio":    desvio,
	}

	if err := json.NewEncoder(w).Encode(dados); err != nil {
		log.Println("Erro ao enviar a resposta:", err)
	}
}

func main() {
	config := mysql.NewConfig()
	config.User = "root"
	config.Passwd = os.Getenv("DB_PASSWORD")
	config.Net = "tcp"
	config.Addr = "127.0.0.1:3306"
	config.DBName = "orcamento_realizado"

	conector, err := mysql.NewConnector(config)
	if err != nil {
		log.Fatal("Configuração do MySQL:", err)
	}

	db := sql.OpenDB(conector)
	defer db.Close()

	log.Println("Testando conexão com o MySQL em", config.Addr)

	ctx, cancelar := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancelar()

	if err := db.PingContext(ctx); err != nil {
		log.Fatal("Falha ao conectar ao MySQL:", err)
	}

	log.Println("MySQL conectado")
	http.HandleFunc("GET /resumo", func(w http.ResponseWriter, r *http.Request) {
		resumo(db, w, r)
	})
	log.Fatal(http.ListenAndServe("127.0.0.1:8080", nil))
}
