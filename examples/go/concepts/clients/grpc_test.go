package clients

import (
	"testing"
	"time"

	"github.com/stretchr/testify/require"
	"google.golang.org/grpc/metadata"

	"example.org/qa/examples/projects/users/transport"
)

func TestAuthorizationIsScopedToOneCall(t *testing.T) {
	parent := metadata.AppendToOutgoingContext(t.Context(), "authorization", "Bearer original", "trace-id", "42")
	client := transport.GRPC{Timeout: time.Second, Token: "actor"}

	call, cancel := client.Context(parent)
	defer cancel()

	outgoing, ok := metadata.FromOutgoingContext(call)
	require.True(t, ok)
	require.Equal(t, []string{"Bearer actor"}, outgoing.Get("authorization"))
	require.Equal(t, []string{"42"}, outgoing.Get("trace-id"))

	original, ok := metadata.FromOutgoingContext(parent)
	require.True(t, ok)
	require.Equal(t, []string{"Bearer original"}, original.Get("authorization"))
}
