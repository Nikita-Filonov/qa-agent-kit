package service_test

import (
	"bytes"
	"context"
	"encoding/json"
	"io"
	"net/http"
	"net/http/httptest"
	"net/url"
	"testing"
	"time"

	"github.com/Nikita-Filonov/axiom"
	"github.com/stretchr/testify/require"

	"example.org/limits/service"
)

type limitPatch struct {
	Limit *int `json:"limit,omitempty"`
}

func TestLimitPatchJSON(t *testing.T) {
	zero, err := json.Marshal(limitPatch{Limit: new(0)})
	require.NoError(t, err)
	require.JSONEq(t, `{"limit":0}`, string(zero))

	empty, err := json.Marshal(limitPatch{})
	require.NoError(t, err)
	require.JSONEq(t, `{}`, string(empty))
}

type accountsClient struct {
	baseURL string
	http    *http.Client
}

var accounts = axiom.DefineFixture("limits.accounts", newAccountsClient)

func newAccountsClient(*axiom.Config) (accountsClient, func(), error) {
	server := httptest.NewServer(service.NewHandler())
	client := server.Client()
	client.Timeout = 3 * time.Second
	client.CheckRedirect = func(*http.Request, []*http.Request) error {
		return http.ErrUseLastResponse
	}
	return accountsClient{baseURL: server.URL, http: client}, server.Close, nil
}

type response struct {
	status int
	body   []byte
}

func (c accountsClient) get(ctx context.Context, id string) (response, error) {
	return c.request(ctx, http.MethodGet, id, nil)
}

func (c accountsClient) patch(ctx context.Context, id string, change limitPatch) (response, error) {
	body, err := json.Marshal(change)
	if err != nil {
		return response{}, err
	}
	return c.request(ctx, http.MethodPatch, id, bytes.NewReader(body))
}

func (c accountsClient) request(ctx context.Context, method, id string, body io.Reader) (response, error) {
	endpoint := c.baseURL + "/accounts/" + url.PathEscape(id)
	req, err := http.NewRequestWithContext(ctx, method, endpoint, body)
	if err != nil {
		return response{}, err
	}
	if body != nil {
		req.Header.Set("Content-Type", "application/json")
	}

	res, err := c.http.Do(req)
	if err != nil {
		return response{}, err
	}
	defer res.Body.Close()
	data, err := io.ReadAll(res.Body)
	return response{status: res.StatusCode, body: data}, err
}
