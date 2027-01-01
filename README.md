# URL-Shortener

See [CONTRIBUTING.md](CONTRIBUTING.md) for the workflow and conventions.

## Run locally

```sh
docker compose up --build
curl localhost:8000/health
```

This starts the app and Postgres. Data is kept in the `pgdata` volume between runs; `docker compose down -v` deletes it. Set `APP_PORT` to use another host port, e.g. `APP_PORT=8002 docker compose up`.

With Compose the app stores links in Postgres. Run without `DATABASE_URL` (e.g. `uv run uvicorn app.main:app`) and it uses a local SQLite file instead.

To run the repository tests against Postgres too, point `TEST_DATABASE_URL` at a server, e.g. `docker run -d -p 55432:5432 -e POSTGRES_PASSWORD=test postgres:17` and `TEST_DATABASE_URL=postgresql://postgres:test@localhost:55432/postgres uv run pytest`.
