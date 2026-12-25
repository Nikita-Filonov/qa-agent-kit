package service_test

import (
	"io"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"

	"github.com/Nikita-Filonov/axiom"
	"github.com/stretchr/testify/require"

	"example.org/limits/service"
)

const (
	travel        = `{"id":"a","label":"Travel","limit":40}`
	zeroTravel    = `{"id":"a","label":"Travel","limit":0}`
	books         = `{"id":"b","label":"Books","limit":60}`
	negativeLimit = `{"detail":"negative limit"}`
)

func TestPatchSpendingLimit(t *testing.T) {
	api := axiom.DefineFixture("accounts API", func(*axiom.Config) (*httptest.Server, func(), error) {
		server := httptest.NewServer(service.NewHandler())
		server.Client().Timeout = 5 * time.Second
		return server, server.Close, nil
	})
	runner := axiom.NewRunner(axiom.WithRunnerFixtures(api))

	cases := []struct {
		name        string
		startAtZero bool
		patch       string
		status      int
		response    string
		persisted   string
	}{
		{
			name:  "explicit zero clears the limit",
			patch: `{"limit":0}`, status: http.StatusOK,
			response: zeroTravel, persisted: zeroTravel,
		},
		{
			name:  "omitted limit preserves the original amount",
			patch: `{}`, status: http.StatusOK,
			response: travel, persisted: travel,
		},
		{
			name:  "negative limit is rejected without changing the original amount",
			patch: `{"limit":-1}`, status: http.StatusUnprocessableEntity,
			response: negativeLimit, persisted: travel,
		},
		{
			name:        "omitted limit preserves a previously saved zero",
			startAtZero: true,
			patch:       `{}`, status: http.StatusOK,
			response: zeroTravel, persisted: zeroTravel,
		},
		{
			name:        "negative limit is rejected without restoring the original amount",
			startAtZero: true,
			patch:       `{"limit":-1}`, status: http.StatusUnprocessableEntity,
			response: negativeLimit, persisted: zeroTravel,
		},
	}

	for _, tc := range cases {
		runner.RunCase(t, axiom.NewCase(axiom.WithCaseName(tc.name)), func(cfg *axiom.Config) {
			server := api.Get(cfg)
			cfg.Step("Check initial accounts", func() {
				checkAccounts(cfg.TB(), server, travel)
			})
			if tc.startAtZero {
				cfg.Step("Save zero and confirm it persisted", func() {
					checkJSON(cfg.TB(), server, http.MethodPatch, "/accounts/a", `{"limit":0}`, http.StatusOK, zeroTravel)
					checkAccounts(cfg.TB(), server, zeroTravel)
				})
			}

			cfg.Step("Patch the Travel account", func() {
				checkJSON(cfg.TB(), server, http.MethodPatch, "/accounts/a", tc.patch, tc.status, tc.response)
			})
			cfg.Step("Verify the saved limit and unchanged Books account", func() {
				checkAccounts(cfg.TB(), server, tc.persisted)
			})
		})
	}
}

func checkAccounts(t testing.TB, server *httptest.Server, wantTravel string) {
	t.Helper()
	checkJSON(t, server, http.MethodGet, "/accounts/a", "", http.StatusOK, wantTravel)
	checkJSON(t, server, http.MethodGet, "/accounts/b", "", http.StatusOK, books)
}

func checkJSON(t testing.TB, server *httptest.Server, method, path, body string, wantStatus int, wantJSON string) {
	t.Helper()
	req, err := http.NewRequestWithContext(t.Context(), method, server.URL+path, strings.NewReader(body))
	require.NoError(t, err)
	if body != "" {
		req.Header.Set("Content-Type", "application/json")
	}

	resp, err := server.Client().Do(req)
	require.NoError(t, err, "%s %s", method, path)
	defer resp.Body.Close()

	data, err := io.ReadAll(resp.Body)
	require.NoError(t, err, "%s %s", method, path)
	require.Equal(t, wantStatus, resp.StatusCode, "%s %s returned %s", method, path, data)
	require.JSONEq(t, wantJSON, string(data), "%s %s", method, path)
}
