// Backend mínimo para encuesta.html (solo librería estándar de Go).
//
//	go run .                  -> http://localhost:8080
//	PORT=9000 DATA=resp.jsonl go run .
//
// Guarda cada respuesta como una línea JSON en un fichero (JSONL).
// No guarda IP, cookies ni ningún identificador: la encuesta es anónima.
package main

import (
	_ "embed"
	"encoding/json"
	"log"
	"net/http"
	"os"
	"sync"
	"time"
)

//go:embed encuesta.html
var pagina []byte

// Campos permitidos (atributo name de cada pregunta) y valor máximo aceptado.
var campos = map[string]int{
	"curso": 8, "sexo": 9, "movil_propio": 1, "duerme_movil": 3, "movil_madrugada": 3,
	"usan_movil_clase": 3, "tiempo_rrss": 9, "varios_perfiles": 1, "perfil_publico": 1,
	"habitos_redes": 3, "desconexion3": 1, "desconexion4": 1, "influencer4": 3,
	"influencer_identidad": 3, "contacto_desconocidos": 3, "contacto_d03": 3,
	"sexting_recibir": 3, "sexting_enviar": 3, "porno_01": 1, "porno_05": 4,
	"frecuencia_juego": 3, "vj_violentos_pegi18": 1, "micropagos": 4, "gasto_lootbox": 4,
	"apuestas": 3, "probabilidad_ganar": 3, "gasto_juego": 4, "normas_08": 3,
	"normas_09": 3, "normas_10": 3,
}

var mu sync.Mutex

func env(k, def string) string {
	if v := os.Getenv(k); v != "" {
		return v
	}
	return def
}

func main() {
	data := env("DATA", "respuestas.jsonl")

	http.HandleFunc("GET /", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		w.Write(pagina)
	})

	http.HandleFunc("POST /api/respuestas", func(w http.ResponseWriter, r *http.Request) {
		var in map[string]int
		r.Body = http.MaxBytesReader(w, r.Body, 4<<10) // 4 KB de sobra
		if err := json.NewDecoder(r.Body).Decode(&in); err != nil {
			http.Error(w, "JSON no válido", http.StatusBadRequest)
			return
		}
		for k, v := range in {
			if max, ok := campos[k]; !ok || v < 0 || v > max {
				http.Error(w, "campo no válido: "+k, http.StatusBadRequest)
				return
			}
		}
		// Solo fecha (sin hora) para no facilitar la identificación.
		out := map[string]any{"fecha": time.Now().Format("2006-01-02"), "respuestas": in}
		linea, _ := json.Marshal(out)

		mu.Lock()
		defer mu.Unlock()
		f, err := os.OpenFile(data, os.O_APPEND|os.O_CREATE|os.O_WRONLY, 0o600)
		if err != nil {
			http.Error(w, "error al guardar", http.StatusInternalServerError)
			return
		}
		defer f.Close()
		f.Write(append(linea, '\n'))
		w.WriteHeader(http.StatusNoContent)
	})

	addr := ":" + env("PORT", "8080")
	log.Printf("Encuesta en http://localhost%s (datos en %s)", addr, data)
	log.Fatal(http.ListenAndServe(addr, nil))
}
