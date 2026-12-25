package runners

import (
	"testing"

	"github.com/Nikita-Filonov/axiom"
	"github.com/stretchr/testify/require"
)

func TestRunnerAndCaseMetadata(t *testing.T) {
	base := axiom.NewRunner(
		axiom.WithRunnerMeta(axiom.WithMetaEpic("Shop"), axiom.WithMetaTag("regression")),
	)
	orders := base.Join(axiom.NewRunner(axiom.WithRunnerMeta(axiom.WithMetaFeature("Orders"))))

	smoke := axiom.NewCase(
		axiom.WithCaseName("Submit order"),
		axiom.WithCaseMeta(axiom.WithMetaTag("smoke")),
	)
	orders.RunCase(t, smoke, func(cfg *axiom.Config) {
		require.Equal(cfg.TB(), "Shop", cfg.Meta.Epic)
		require.Equal(cfg.TB(), "Orders", cfg.Meta.Feature)
		require.ElementsMatch(cfg.TB(), []string{"regression", "smoke"}, cfg.Meta.Tags)
	})

	orders.RunCase(t, axiom.NewCase(axiom.WithCaseName("Cancel order")), func(cfg *axiom.Config) {
		require.Equal(cfg.TB(), []string{"regression"}, cfg.Meta.Tags)
	})
}
