Use service.create_app() through ASGI. GET /cards/A and /cards/B return 200 and
{"id":"A","expiry":7} or {"id":"B","expiry":9}. PATCH /cards/A updates expiry.
Omitting expiry preserves it, JSON null clears it, and zero is valid. Successful PATCH
returns 200, the complete card and X-Card: A. Negative integers return 409 and
{"detail":"past"}. Numeric strings return 422 for the expiry field. Neither failure
writes data. Verify persisted state, including the other card. Types and keys matter.
