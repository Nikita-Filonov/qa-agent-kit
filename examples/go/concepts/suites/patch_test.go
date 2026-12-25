package suites

import (
	"testing"

	"github.com/Nikita-Filonov/axiom"
	"github.com/stretchr/testify/require"

	"example.org/qa/examples/concepts/builders"
)

type profileSuite struct{ axiom.Suite }

func TestProfile(t *testing.T) {
	suite := axiom.NewSuiteFactory(t, func() *profileSuite { return &profileSuite{} })
	suite.Test("Rename", (*profileSuite).Rename)
	suite.Test("Disable", (*profileSuite).Disable)
	suite.Run()
}

func (s *profileSuite) Rename() {
	testCase := axiom.NewCase(
		axiom.WithCaseID("PROFILE-1"),
		axiom.WithCaseName("Rename leaves account status alone"),
	)

	s.RunCase(testCase, func(cfg *axiom.Config) {
		change := builders.ProfilePatch{}.WithName("Grace")

		require.Equal(cfg.TB(), new("Grace"), change.Name)
		require.Nil(cfg.TB(), change.Enabled)
	})
}

func (s *profileSuite) Disable() {
	testCase := axiom.NewCase(
		axiom.WithCaseID("PROFILE-2"),
		axiom.WithCaseName("Disable leaves name alone"),
	)

	s.RunCase(testCase, func(cfg *axiom.Config) {
		change := builders.ProfilePatch{}.WithEnabled(false)

		require.Equal(cfg.TB(), new(false), change.Enabled)
		require.Nil(cfg.TB(), change.Name)
	})
}
