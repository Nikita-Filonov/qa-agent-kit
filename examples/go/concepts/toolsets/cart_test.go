package toolsets

import (
	"testing"

	"github.com/Nikita-Filonov/axiom"
	"github.com/stretchr/testify/require"
)

var cart = axiom.DefineFixture("cart", newCart)

func newCart(*axiom.Config) (map[string]int, func(), error) {
	return make(map[string]int), nil, nil
}

type shopTools struct {
	cfg *axiom.Config
}

func newShopTools(cfg *axiom.Config) shopTools {
	return shopTools{cfg: cfg}
}

func (t shopTools) Cart() map[string]int {
	return cart.Get(t.cfg)
}

var shop = axiom.NewToolset("shop", newShopTools)

func TestLazyCart(t *testing.T) {
	public := axiom.NewRunner(axiom.WithRunnerHooks(axiom.WithBeforeTest(shop.Bind)))
	private := public.Join(axiom.NewRunner(axiom.WithRunnerFixtures(cart)))

	browse := axiom.NewCase(axiom.WithCaseName("Browsing requires no cart"))
	public.RunCase(t, browse, shop.Action(func(cfg *axiom.Config, tools shopTools) {
		require.Same(cfg.TB(), cfg, tools.cfg)
	}))

	add := axiom.NewCase(axiom.WithCaseName("Private actions reuse this attempt's cart"))
	private.RunCase(t, add, shop.Action(func(cfg *axiom.Config, tools shopTools) {
		tools.Cart()["TEA"] = 2

		require.Equal(cfg.TB(), 2, tools.Cart()["TEA"])
	}))
}
