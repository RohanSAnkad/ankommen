# Deployment on Render and Neon

The public site uses two free services in Frankfurt: [Neon](https://neon.com) hosts the PostgreSQL database and
[Render](https://render.com) builds and runs the Docker image from this repository. Render provides the address
`https://<name>.onrender.com` and the HTTPS certificate. Time needed: about 10 minutes.

## 1. Create the database on Neon

1. Open <https://console.neon.tech> and create a project: name `ankommen`, PostgreSQL 17, region
   **AWS Europe Central 1 (Frankfurt)**.
2. Click **Connect** and copy the connection string. It looks like
   `postgresql://<user>:<password>@ep-....eu-central-1.aws.neon.tech/neondb?sslmode=require`.

The string contains the database password. Keep it out of Git, issues and chats. Both the direct and the pooled
(`-pooler`) string work.

## 2. Create the web service on Render

1. Open <https://dashboard.render.com/blueprints>, choose **New Blueprint Instance** and select this repository.
   Render reads [`render.yaml`](../render.yaml).
2. Fill in the two values it asks for:

| Variable | Value |
|---|---|
| `DATABASE_URL` | The connection string from Neon |
| `DJANGO_SUPERUSER_PASSWORD` | A private password for `/admin/` |

3. Click **Apply**. The first build takes a few minutes.

On every start the container migrates the database, loads the catalogue, creates the admin user if it is missing
and resets the demo user. No manual database step is needed.

## 3. Check

Open `https://<name>.onrender.com/health/`. It answers `{"status": "ok"}` when the app reaches the database.
Then log in with the demo account from the README.

## Good to know

- **Sleep:** after 15 minutes without visitors Render stops the service, and Neon suspends the database after
  5 minutes without queries. The next visit wakes both and takes about a minute. Data is kept.
- **Limits:** Render gives 750 free hours per month for all free services of a workspace together. Neon gives
  each free project 1 GB of storage and 100 compute hours per month.
- **Updates:** a push to `main` is deployed when CI has passed.
- **Backup:** `pg_dump "<connection string>" > backup.sql`

## Moving data from a Compose installation

Only needed to keep accounts from an older installation. Do it while the new database is still empty, before
step 2:

```bash
docker compose exec -T db pg_dump -U ankommen --no-owner --no-privileges ankommen > ankommen.sql
psql "<Neon connection string>" -v ON_ERROR_STOP=1 -f ankommen.sql
```

## Troubleshooting

| Problem | Solution |
|---|---|
| Log ends with "Database not reachable after 60 seconds" | `DATABASE_URL` is wrong. Copy the string from Neon again. |
| "Bad Request (400)" on a custom domain | Add the domain to `DJANGO_ALLOWED_HOSTS` and `https://<domain>` to `DJANGO_CSRF_TRUSTED_ORIGINS`. |
| Changed admin password has no effect | The variable is only used to create the user. Change the password in `/admin/`. |
