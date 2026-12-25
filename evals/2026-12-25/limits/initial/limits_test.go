package service_test

import (
	"fmt"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"

	"github.com/Nikita-Filonov/axiom"
	"github.com/stretchr/testify/require"

	"example.org/limits/service"
)

type limitsSuite struct{ axiom.Suite }

var accounts = axiom.DefineFixture("limits.accounts", newAccountsClient)
var tools = axiom.NewToolset("limits.tools", newLimitTools)

func newAccountsClient(*axiom.Config) (accountsClient, func(), error) {
	server := httptest.NewServer(service.NewHandler())
	client := server.Client()
	client.Timeout = 3 * time.Second
	client.CheckRedirect = func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }
	return accountsClient{baseURL: server.URL, http: client}, server.Close, nil
}

type limitTools struct {
	cfg    *axiom.Config
	client accountsClient
}

func newLimitTools(cfg *axiom.Config) limitTools {
	return limitTools{cfg: cfg, client: accounts.Get(cfg)}
}

func TestSpendingLimits(t *testing.T) {
	runner := axiom.NewRunner(
		axiom.WithRunnerFixtures(accounts),
		axiom.WithRunnerHooks(axiom.WithBeforeTest(tools.Bind)),
	)
	suite := axiom.NewSuiteFactory(t, func() *limitsSuite { return &limitsSuite{} },
		axiom.WithSuiteConfigRunner(runner),
	)
	suite.Test("SetZero", (*limitsSuite).SetZero)
	suite.Test("OmitLimit", (*limitsSuite).OmitLimit)
	suite.Test("OmitAfterZero", (*limitsSuite).OmitAfterZero)
	suite.Test("RejectNegative", (*limitsSuite).RejectNegative)
	suite.Run()
}

func (s *limitsSuite) SetZero() {
	tc := axiom.NewCase(axiom.WithCaseName("An explicit zero clears the travel limit"))
	s.RunCase(tc, tools.Action(func(_ *axiom.Config, t limitTools) {
		t.checkStoredAccounts(40)
		t.checkAcceptedPatch(limitPatch{Limit: new(0)}, 0)
		t.checkStoredAccounts(0)
	}))
}

func (s *limitsSuite) OmitLimit() {
	tc := axiom.NewCase(axiom.WithCaseName("An empty patch preserves the initial travel limit"))
	s.RunCase(tc, tools.Action(func(_ *axiom.Config, t limitTools) {
		t.checkStoredAccounts(40)
		t.checkAcceptedPatch(limitPatch{}, 40)
		t.checkStoredAccounts(40)
	}))
}

func (s *limitsSuite) OmitAfterZero() {
	tc := axiom.NewCase(axiom.WithCaseName("An empty patch preserves a previously saved zero"))
	s.RunCase(tc, tools.Action(func(_ *axiom.Config, t limitTools) {
		t.checkStoredAccounts(40)
		t.checkAcceptedPatch(limitPatch{Limit: new(0)}, 0)
		t.checkStoredAccounts(0)

		t.checkAcceptedPatch(limitPatch{}, 0)
		t.checkStoredAccounts(0)
	}))
}

func (s *limitsSuite) RejectNegative() {
	tc := axiom.NewCase(axiom.WithCaseName("A negative limit is rejected without changing either account"))
	s.RunCase(tc, tools.Action(func(cfg *axiom.Config, t limitTools) {
		t.checkStoredAccounts(40)
		cfg.Step("Reject the negative travel limit", func() {
			result, err := t.client.patch(cfg.Context.Raw, "a", limitPatch{Limit: new(-1)})
			check := require.New(cfg.TB())
			check.NoError(err, "PATCH /accounts/a returned %d", result.Status)
			check.Equal(http.StatusUnprocessableEntity, result.Status)
			check.Equal("negative limit", result.Error.Detail)
		})
		t.checkStoredAccounts(40)
	}))
}

func travel(limit int) account {
	return account{ID: "a", Label: "Travel", Limit: &limit}
}

func (t limitTools) checkAcceptedPatch(change limitPatch, wantLimit int) {
	t.cfg.Step(fmt.Sprintf("PATCH returns the travel account with limit %d", wantLimit), func() {
		result, err := t.client.patch(t.cfg.Context.Raw, "a", change)
		t.checkAccount("PATCH", result, err, travel(wantLimit))
	})
}

func (t limitTools) checkStoredAccounts(travelLimit int) {
	books := account{ID: "b", Label: "Books", Limit: new(60)}
	for _, want := range []account{travel(travelLimit), books} {
		t.cfg.Step("Read back "+want.Label, func() {
			result, err := t.client.get(t.cfg.Context.Raw, want.ID)
			t.checkAccount("GET", result, err, want)
		})
	}
}

func (t limitTools) checkAccount(method string, result accountResponse, err error, want account) {
	check := require.New(t.cfg.TB())
	check.NoError(err, "%s /accounts/%s returned %d", method, want.ID, result.Status)
	check.Equal(http.StatusOK, result.Status, "%s /accounts/%s: %s", method, want.ID, result.Error.Detail)
	check.Equal(want, result.Account, "%s /accounts/%s", method, want.ID)
}
