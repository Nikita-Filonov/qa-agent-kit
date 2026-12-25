package clients

import (
	"encoding/json"
	"io"
	"net/http"
	"net/http/httptest"
	"testing"

	"github.com/stretchr/testify/require"

	"example.org/qa/examples/projects/users/clients/httpclients"
	"example.org/qa/examples/projects/users/models"
	"example.org/qa/examples/projects/users/transport"
)

func rejectEmptyName(w http.ResponseWriter, r *http.Request) {
	var request models.UpdateUserRequest
	err := json.NewDecoder(r.Body).Decode(&request)
	if err != nil || request.FirstName == nil || *request.FirstName != "" {
		w.WriteHeader(http.StatusBadRequest)
		return
	}
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusUnprocessableEntity)
	_, _ = w.Write([]byte(`{"detail":"empty first name"}`))
}

func TestUpdatePreservesValidationResponse(t *testing.T) {
	mux := http.NewServeMux()
	mux.HandleFunc("PATCH /users/42", rejectEmptyName)
	server := httptest.NewServer(mux)
	t.Cleanup(server.Close)
	client := httpclients.UsersClient{
		Transport: transport.HTTP{Client: server.Client(), BaseURL: server.URL},
	}

	response, err := client.Update(t.Context(), "42", models.UpdateUserRequest{FirstName: new("")})

	require.NoError(t, err)
	require.Equal(t, http.StatusUnprocessableEntity, response.Status)
	require.Equal(t, "empty first name", response.Error.Detail)
}

func TestUpdatePreservesStatusOnTruncatedBody(t *testing.T) {
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, _ *http.Request) {
		w.Header().Set("Content-Length", "30")
		w.WriteHeader(http.StatusUnprocessableEntity)
		_, _ = w.Write([]byte(`{"detail":`))
	}))
	t.Cleanup(server.Close)
	client := httpclients.UsersClient{
		Transport: transport.HTTP{Client: server.Client(), BaseURL: server.URL},
	}

	response, err := client.Update(t.Context(), "42", models.UpdateUserRequest{FirstName: new("")})

	require.ErrorIs(t, err, io.ErrUnexpectedEOF)
	require.Equal(t, http.StatusUnprocessableEntity, response.Status)
}
