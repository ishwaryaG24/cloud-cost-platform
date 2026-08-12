# Cloud Cost Optimization Platform — Frontend

React (Vite) dashboard that connects to the FastAPI backend and renders
live cost, budget, idle-resource, recommendation, and forecast data.

## 1. Start the Backend First

This frontend expects the backend running at `http://127.0.0.1:8000`.
See `../backend/README.md` — in short:

```bash
cd ../backend
pip install -r requirements.txt
python seed_data.py
uvicorn main:app --reload
```

## 2. Install & Run the Frontend

In a **separate terminal**:

```bash
cd frontend
npm install
npm run dev
```

Open **http://127.0.0.1:5173** in your browser.

## 3. Auto-Refresh

Every page now polls its backend endpoint(s) every 30 seconds, so new
cost data synced by the backend (see `../backend/README.md` section 5)
shows up without a manual page reload. See `src/usePolling.js`.

## 4. What You'll See

| Page | Route | Data Source |
|---|---|---|
| Home | `/` | `/api/costs/summary`, `/api/costs/trend` |
| Analytics | `/analytics` | `/api/costs/by-service` |
| Idle Resources | `/idle` | `/api/idle-resources` |
| Recommendations | `/recommendations` | `/api/recommendations` |
| Budget Alerts | `/budgets` | `/api/budgets` |
| Forecast | `/forecast` | `/api/forecast` |

## 5. Changing the Backend URL

If your backend runs somewhere other than `127.0.0.1:8000`, edit
`src/api.js`:

```js
const BASE_URL = "http://127.0.0.1:8000";
```

## 6. Troubleshooting

**"Couldn't reach the backend" message on every page** — the backend
isn't running, or is running on a different port. Confirm you can open
`http://127.0.0.1:8000/docs` in your browser first.

**Blank page / console errors about CORS** — make sure you didn't
change `allow_origins` in the backend's `main.py` to something that
excludes `http://127.0.0.1:5173`.

## 7. Building for Production

```bash
npm run build
```

Output goes to `dist/` — deploy that folder to Vercel, Netlify, or any
static host. Update `BASE_URL` in `src/api.js` to your deployed
backend's URL before building.
