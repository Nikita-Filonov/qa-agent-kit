package fixtures

import (
	"os"
	"testing"

	"github.com/Nikita-Filonov/axiom"
	"github.com/stretchr/testify/require"
)

var upload = axiom.DefineFixture("upload", newUpload)

func newUpload(cfg *axiom.Config) (string, func(), error) {
	file, err := os.CreateTemp("", "upload-*.txt")
	if err != nil {
		return "", nil, err
	}
	path := file.Name()
	cleanup := func() {
		if err := os.Remove(path); err != nil {
			cfg.TB().Errorf("remove upload: %v", err)
		}
	}
	if err := file.Close(); err != nil {
		cleanup()
		return "", nil, err
	}
	return path, cleanup, nil
}

func TestUploadLifetime(t *testing.T) {
	runner := axiom.NewRunner(axiom.WithRunnerFixtures(upload))
	for _, name := range []string{"first upload", "second upload"} {
		var path string
		runner.RunCase(t, axiom.NewCase(axiom.WithCaseName(name)), func(cfg *axiom.Config) {
			path = upload.Get(cfg)
			require.FileExists(cfg.TB(), path)
			require.Equal(cfg.TB(), path, upload.Get(cfg))
		})
		require.NotEmpty(t, path)
		require.NoFileExists(t, path)
	}
}
