package service_test

import (
	"encoding/json"
	"net/http"
	"testing"

	"github.com/Nikita-Filonov/axiom"
	"github.com/stretchr/testify/require"
)

type limitsSuite struct{ axiom.Suite }

func TestSpendingLimits(t *testing.T) {
	runner := axiom.NewRunner(
		axiom.WithRunnerFixtures(accounts),
		axiom.WithRunnerHooks(axiom.WithBeforeTest(limits.Bind)),
	)
	suite := axiom.NewSuiteFactory(t, func() *limitsSuite { return &limitsSuite{} },
		axiom.WithSuiteConfigRunner(runner))
	suite.Test("SetZero", (*limitsSuite).SetZero)
	suite.Test("OmitLimit", (*limitsSuite).OmitLimit)
	suite.Test("RejectNegative", (*limitsSuite).RejectNegative)
	suite.Run()
}

func (s *limitsSuite) SetZero() {
	testCase := axiom.NewCase(axiom.WithCaseID("LIMITS-1"),
		axiom.WithCaseName("An explicit zero replaces the stored limit"))
	s.RunCase(testCase, limits.Action(func(_ *axiom.Config, checks accountChecks) {
		checks.stored(40)
		checks.patch(limitPatch{Limit: new(0)}, http.StatusOK, travel(0))
		checks.stored(0)
	}))
}

func (s *limitsSuite) OmitLimit() {
	testCase := axiom.NewCase(axiom.WithCaseID("LIMITS-2"),
		axiom.WithCaseName("An empty patch preserves the current limit"))
	s.RunCase(testCase, limits.Action(func(_ *axiom.Config, checks accountChecks) {
		checks.setLimit(17)
		checks.patch(limitPatch{}, http.StatusOK, travel(17))
		checks.stored(17)
	}))
}

func (s *limitsSuite) RejectNegative() {
	testCase := axiom.NewCase(axiom.WithCaseID("LIMITS-3"),
		axiom.WithCaseName("A negative limit is rejected without changing either account"))
	s.RunCase(testCase, limits.Action(func(_ *axiom.Config, checks accountChecks) {
		checks.setLimit(17)
		checks.patch(limitPatch{Limit: new(-1)}, http.StatusUnprocessableEntity,
			map[string]string{"detail": "negative limit"})
		checks.stored(17)
	}))
}

type account struct {
	ID    string `json:"id"`
	Label string `json:"label"`
	Limit int    `json:"limit"`
}

func travel(limit int) account {
	return account{ID: "a", Label: "Travel", Limit: limit}
}

type accountChecks struct {
	cfg    *axiom.Config
	client accountsClient
}

var limits = axiom.NewToolset("limits.checks", newAccountChecks)

func newAccountChecks(cfg *axiom.Config) accountChecks {
	return accountChecks{cfg: cfg, client: accounts.Get(cfg)}
}

func (c accountChecks) setLimit(limit int) {
	c.stored(40)
	c.patch(limitPatch{Limit: &limit}, http.StatusOK, travel(limit))
	c.stored(limit)
}

func (c accountChecks) stored(limit int) {
	for _, want := range []account{travel(limit), {ID: "b", Label: "Books", Limit: 60}} {
		c.cfg.Step("Read account "+want.ID, func() {
			got, err := c.client.get(c.cfg.Context.Raw, want.ID)
			c.checkResponse("GET /accounts/"+want.ID, got, err, http.StatusOK, want)
		})
	}
}

func (c accountChecks) patch(change limitPatch, status int, want any) {
	c.cfg.Step("Patch account a", func() {
		got, err := c.client.patch(c.cfg.Context.Raw, "a", change)
		c.checkResponse("PATCH /accounts/a", got, err, status, want)
	})
}

func (c accountChecks) checkResponse(operation string, got response, err error, status int, want any) {
	check := require.New(c.cfg.TB())
	check.NoError(err, "%s (HTTP %d)", operation, got.status)
	check.Equal(status, got.status, "%s returned %s", operation, got.body)
	// Compare complete JSON objects so a missing, null or renamed limit cannot pass as zero.
	expected, err := json.Marshal(want)
	check.NoError(err)
	check.JSONEq(string(expected), string(got.body), operation)
}
