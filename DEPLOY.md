# Docker deployment

## First-time setup

Install Docker Engine and Docker Compose, then clone your fork and enter the repository.

```bash
cp .env.example .env
```

Set `SPOND_USERNAME` and `SPOND_PASSWORD` in `.env`, and optionally configure `KIDS_CONFIG`.
Generate a unique bearer token with `openssl rand -hex 32` and put it in `MCP_AUTH_TOKEN`.
Keep `.env` private and never commit it. The deployment requires a token unless native caller files are configured instead.

```bash
docker compose up -d
```

Compose builds the image if it is not already available locally. To build explicitly, use `docker compose build`.
The container listens on port 8080 and publishes it only on the Docker host's loopback interface.
If `PORT` is changed, update the container side of the port mapping in `compose.yaml` as well.

The deployment entrypoint converts `MCP_AUTH_TOKEN` into an upstream-compatible `read` caller file in `/tmp`.
The token remains in the container environment and the temporary filesystem; protect Docker access accordingly.
For upstream's native multi-caller configuration, mount a caller directory and set `MCP_CALLERS_DIR` instead. It takes precedence over `MCP_AUTH_TOKEN`.
To require a separate write token, configure both `read` and `write` groups in that directory and set `WRITE_REQUIRES_WRITE_GROUP=true`.
Otherwise the read token also permits write tools, including event responses.
The current application ignores `BASE_URL`.

The container defaults to UTC. Set `TZ` in `.env` to an IANA timezone such as `America/New_York` to display log timestamps in local time.
This only changes timestamp display; the server's clock calculations remain UTC and Spond event times remain in `Europe/Oslo`.

## Check health

```bash
docker compose ps
curl -fsS http://127.0.0.1:8080/health
docker compose logs --tail=100 spond
```

The health endpoint returns `ok` without authentication. It only confirms that the HTTP server is running; Spond login is attempted when a tool is called, not at startup.

## Connect Claude

The SSE endpoint is `http://127.0.0.1:8080/sse` on the Docker host and requires an `Authorization: Bearer <token>` header.
For Claude's hosted connectors or Messages API, expose the server at a publicly reachable HTTPS URL such as `https://spond.example.com/sse` using a reverse proxy.
Forward both `/sse` and `/messages/`, preserve the authorization header, and support long-lived SSE connections.
To use a proxy on a Docker network, uncomment the network example in `compose.yaml` and remove the host port binding.
Do not expose an unauthenticated proxy or place the token in a URL.

In Claude, add the HTTPS URL as a custom connector and configure the `Authorization` request header as `Bearer <your MCP_AUTH_TOKEN>` if your organization has access to static request headers.
Anthropic describes this feature as a limited-availability beta; otherwise a compatible OAuth gateway or another MCP client that supports bearer headers is required.
See [Anthropic's connector authentication documentation](https://claude.com/docs/connectors/building/authentication).
The [Messages API MCP connector](https://platform.claude.com/docs/en/agents-and-tools/mcp-connector) also accepts an `authorization_token` and requires a publicly reachable HTTPS server.

## Update the image

After GitHub Actions publishes an updated image, pull and recreate the container:

```bash
docker compose pull && docker compose up -d
```

If the GHCR package is private, authenticate Docker with a GitHub token that can read the package, or make the package public.
Changes to `.env` also require recreating the container.

## Sync the fork

Ensure your working tree is clean, then merge upstream into your fork's `main` and push it:

```bash
git switch main
git fetch upstream
git merge upstream/main
git push origin main
```

Resolve any merge conflicts before pushing. If your deployment changes are still on `docker-deploy`, merge the updated `main` into that branch as well and update its pull request.
Once the deployment workflow is on `main`, pushes there build and publish `latest`; version tags publish semantic-version tags and every build publishes a SHA tag.
