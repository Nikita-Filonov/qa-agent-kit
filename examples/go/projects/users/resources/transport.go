package resources

import (
	"net/http"
	"os"
	"time"

	"github.com/Nikita-Filonov/axiom"
	"google.golang.org/grpc"
	"google.golang.org/grpc/credentials/insecure"
)

type Settings struct {
	HTTPURL     string
	GRPCAddress string
	Timeout     time.Duration
}

var Config = axiom.DefineResource("config", func(*axiom.Runner) (Settings, func(), error) {
	return Settings{
		HTTPURL:     env("USERS_HTTP_URL", "http://127.0.0.1:8200/api/v1"),
		GRPCAddress: env("USERS_GRPC_ADDRESS", "127.0.0.1:9200"),
		Timeout:     3 * time.Second,
	}, nil, nil
})

func env(key, fallback string) string {
	if value := os.Getenv(key); value != "" {
		return value
	}
	return fallback
}

var HTTP = axiom.DefineResource("http", func(r *axiom.Runner) (*http.Client, func(), error) {
	client := &http.Client{Timeout: Config.Get(r).Timeout, Transport: &http.Transport{}}
	return client, client.CloseIdleConnections, nil
})

var GRPC = axiom.DefineResource("grpc", func(r *axiom.Runner) (*grpc.ClientConn, func(), error) {
	conn, err := grpc.NewClient(
		Config.Get(r).GRPCAddress,
		grpc.WithTransportCredentials(insecure.NewCredentials()),
	)
	if err != nil {
		return nil, nil, err
	}
	return conn, func() { _ = conn.Close() }, nil
})
