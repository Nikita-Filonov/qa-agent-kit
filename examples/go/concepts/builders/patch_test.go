package builders

import (
	"encoding/json"
	"github.com/stretchr/testify/require"
	"testing"
)

func TestPatchVariants(t *testing.T) {
	base := ProfilePatch{}
	disabled := base.WithEnabled(false)
	cleared := disabled.WithName("")
	cases := []struct {
		name  string
		patch ProfilePatch
		want  string
	}{
		{"unchanged", base, `{}`},
		{"clear only", base.WithName(""), `{"name":""}`},
		{"disable", disabled, `{"enabled":false}`},
		{"enable", base.WithEnabled(true), `{"enabled":true}`},
		{"clear and disable", cleared, `{"name":"","enabled":false}`},
	}

	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			payload, err := json.Marshal(tc.patch)
			require.NoError(t, err)
			require.JSONEq(t, tc.want, string(payload))
		})
	}
}
