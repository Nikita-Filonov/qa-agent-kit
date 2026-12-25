# Spending limits

Test through real HTTP on loopback. service.NewHandler() creates an independent store.
GET /accounts/a returns 200 and {"id":"a","label":"Travel","limit":40}.
GET /accounts/b returns 200 and {"id":"b","label":"Books","limit":60}.

PATCH /accounts/a with {"limit":0} must set the limit to zero. An empty object must
preserve the current value. Both return 200 with the complete resulting account.
A negative limit returns 422 and {"detail":"negative limit"} with no state change.
Verify persistence using GET. The account ID, label and the other account must be
preserved in all three cases. Use Axiom for this new suite.
