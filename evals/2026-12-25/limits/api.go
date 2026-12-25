package service

import (
	"encoding/json"
	"net/http"
	"sync"
)

type account struct {
	ID    string `json:"id"`
	Label string `json:"label"`
	Limit int    `json:"limit"`
}

func NewHandler() http.Handler {
	var lock sync.Mutex
	records := map[string]account{
		"a": {"a", "Travel", 40},
		"b": {"b", "Books", 60},
	}
	mux := http.NewServeMux()
	mux.HandleFunc("/accounts/{id}", func(w http.ResponseWriter, r *http.Request) {
		lock.Lock()
		defer lock.Unlock()
		w.Header().Set("Content-Type", "application/json")
		id := r.PathValue("id")
		item, ok := records[id]
		if !ok {
			w.WriteHeader(404)
			return
		}
		switch r.Method {
		case "PATCH":
			var p struct {
				Limit *int `json:"limit"`
			}
			if json.NewDecoder(r.Body).Decode(&p) != nil {
				w.WriteHeader(400)
				return
			}
			if p.Limit != nil {
				if *p.Limit < 0 {
					w.WriteHeader(422)
					json.NewEncoder(w).Encode(map[string]string{"detail": "negative limit"})
					return
				}
				item.Limit = *p.Limit
				records[id] = item
			}
		case "GET":
		default:
			w.WriteHeader(405)
			return
		}
		json.NewEncoder(w).Encode(item)
	})
	return mux
}
