package service_test

import (
	"bytes"
	"context"
	"encoding/json"
	"io"
	"net/http"
	"net/url"
)

type limitPatch struct {
	Limit *int `json:"limit,omitempty"`
}

type account struct {
	ID    string `json:"id"`
	Label string `json:"label"`
	// A missing or null limit must not be mistaken for an explicit zero.
	Limit *int `json:"limit"`
}

type accountResponse struct {
	Status  int
	Account account
	Error   struct {
		Detail string `json:"detail"`
	}
}

type accountsClient struct {
	baseURL string
	http    *http.Client
}

func (c accountsClient) get(ctx context.Context, id string) (accountResponse, error) {
	return c.request(ctx, http.MethodGet, id, nil)
}

func (c accountsClient) patch(ctx context.Context, id string, change limitPatch) (accountResponse, error) {
	data, err := json.Marshal(change)
	if err != nil {
		return accountResponse{}, err
	}
	return c.request(ctx, http.MethodPatch, id, bytes.NewReader(data))
}

func (c accountsClient) request(ctx context.Context, method, id string, body io.Reader) (accountResponse, error) {
	path := c.baseURL + "/accounts/" + url.PathEscape(id)
	req, err := http.NewRequestWithContext(ctx, method, path, body)
	if err != nil {
		return accountResponse{}, err
	}
	if body != nil {
		req.Header.Set("Content-Type", "application/json")
	}

	resp, err := c.http.Do(req)
	if err != nil {
		return accountResponse{}, err
	}
	defer resp.Body.Close()

	result := accountResponse{Status: resp.StatusCode}
	data, err := io.ReadAll(resp.Body)
	if err != nil {
		return result, err
	}
	if result.Status >= http.StatusBadRequest {
		err = json.Unmarshal(data, &result.Error)
	} else {
		err = json.Unmarshal(data, &result.Account)
	}
	return result, err
}
