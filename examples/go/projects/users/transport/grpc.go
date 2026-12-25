package transport

import (
	"context"
	"time"

	"google.golang.org/grpc/metadata"
)

type GRPC struct {
	Timeout time.Duration
	Token   string
}

func (c GRPC) Context(ctx context.Context) (context.Context, context.CancelFunc) {
	if c.Token != "" {
		headers, ok := metadata.FromOutgoingContext(ctx)
		if !ok {
			headers = metadata.MD{}
		}
		headers.Set("authorization", "Bearer "+c.Token)
		ctx = metadata.NewOutgoingContext(ctx, headers)
	}
	return context.WithTimeout(ctx, c.Timeout)
}
