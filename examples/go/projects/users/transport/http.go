package transport

import (
	"bytes"
	"context"
	"encoding/json"
	"io"
	"net/http"
	"strings"
)

type HTTP struct {
	Client  *http.Client
	BaseURL string
	Token   string
}

type Response struct {
	Status int
	Body   []byte
}

func (c HTTP) DoJSON(ctx context.Context, method, path string, input any) (Response, error) {
	payload, err := json.Marshal(input)
	if err != nil {
		return Response{}, err
	}

	endpoint := strings.TrimRight(c.BaseURL, "/") + path
	req, err := http.NewRequestWithContext(ctx, method, endpoint, bytes.NewReader(payload))
	if err != nil {
		return Response{}, err
	}
	req.Header.Set("Content-Type", "application/json")
	if c.Token != "" {
		req.Header.Set("Authorization", "Bearer "+c.Token)
	}

	response, err := c.Client.Do(req)
	if err != nil {
		return Response{}, err
	}
	defer response.Body.Close()

	body, err := io.ReadAll(response.Body)
	return Response{Status: response.StatusCode, Body: body}, err
}
