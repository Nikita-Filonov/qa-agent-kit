# Reading queue

Serve index.html in Chromium through a local Playwright route at https://reading.example/.
No real backend is available. GET /api/articles returns an ordered JSON array of
{id, title, saved}. Use two initially unsaved articles with the same title and distinct IDs.

Save the second article. Each click must send one PATCH /api/articles/{id} with JSON
{"saved":true}. A 204 changes only that article's Save button to Unsave (pressed),
shows "Saved" and preserves both articles and order. On 503 the item must stay unsaved,
show "Try again" and allow retry on the same page. A successful retry must save it.
