# Blood Bank Platform

Prototype: donor/requester signup, search & match, in-app chat.

## CI/CD (GitHub Actions)

`.github/workflows/ci-cd.yml` runs on every push and pull request to `main`:

- **Backend tests** — `python -m unittest discover -s tests -v`
- **Frontend checks** — `npm ci`, `npm run lint`, `npm run build`
- **Production Docker build** — builds `Dockerfile` without pushing
- **Deploy to Render** — only after all checks pass on a push to `main`

### One-time deploy setup

1. In Render Dashboard, open the `bloodcoord` service → **Settings** → **Deploy Hooks** → **Create Deploy Hook** (branch `main`).
2. Copy the generated URL.
3. In GitHub → repository **Settings** → **Secrets and variables** → **Actions** → **New repository secret**:
   - Name: `RENDER_DEPLOY_HOOK_URL`
   - Value: the deploy hook URL from step 2

Pushing to `main` will now deploy automatically once CI is green.
