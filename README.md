# URL-Shortener

See [CONTRIBUTING.md](CONTRIBUTING.md) for the workflow and conventions.

## Run locally

```sh
docker compose up --build
curl localhost:8000/health
```

This starts the app and Postgres. Data is kept in the `pgdata` volume between runs; `docker compose down -v` deletes it. Set `APP_PORT` to use another host port, e.g. `APP_PORT=8002 docker compose up`.

The app still stores links in SQLite inside its container; switching it to Postgres is #62.
