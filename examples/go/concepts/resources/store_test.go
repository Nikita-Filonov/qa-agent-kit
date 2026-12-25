package resources

import (
	"os"
	"testing"

	"github.com/Nikita-Filonov/axiom"
	"github.com/stretchr/testify/require"
)

var store = axiom.DefineResource("upload.store", newStore)

func newStore(*axiom.Runner) (string, func(), error) {
	path, err := os.MkdirTemp("", "uploads-*")
	if err != nil {
		return "", nil, err
	}
	return path, func() { _ = os.Remove(path) }, nil
}

func TestRunnerOwnsTheStore(t *testing.T) {
	var directory string
	t.Run("shared runner", func(t *testing.T) {
		runner := axiom.NewRunner(axiom.WithRunnerResources(store))

		runner.RunCase(t, axiom.NewCase(axiom.WithCaseName("open store")), func(cfg *axiom.Config) {
			directory = store.Get(cfg.Runner)
			require.DirExists(cfg.TB(), directory)
		})

		runner.RunCase(t, axiom.NewCase(axiom.WithCaseName("reuse store")), func(cfg *axiom.Config) {
			require.Equal(cfg.TB(), directory, store.Get(cfg.Runner))
			require.DirExists(cfg.TB(), directory)
		})
	})

	require.NotEmpty(t, directory)
	require.NoDirExists(t, directory)
}
