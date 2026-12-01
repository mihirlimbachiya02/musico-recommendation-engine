# Musico YT

Musico is a Python music discovery app built with Streamlit.

- Search YouTube Music for songs, artists, and albums.
- Play tracks and get recommendations.
- Save songs, build playlists, and browse your listening history.
- Store your personal music library in MongoDB Atlas.
- Sign in with Google.

## Run locally

1. Install Python.
2. Open a terminal in the project folder.
3. Install the project packages:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env`.
5. Edit `.env` and add your MongoDB Atlas connection string and Google OAuth credentials.
6. Start the app:

   ```powershell
   python run.py
   ```

7. Open the local URL printed in the terminal.

For local development only, you can set `MUSICO_DEV_AUTH_BYPASS=1` in `.env` to skip Google sign-in and use local JSON storage. Do not enable this option in production.

## Deploy to Render

### 1. Prepare MongoDB Atlas

1. Create a MongoDB Atlas cluster and database user.
2. Copy the cluster connection string for `MONGO_URI`.
3. Configure Atlas Network Access to allow connections from your Render service. Prefer the service's outbound IP addresses when available.

### 2. Create the Render service

1. Push the project to a Git provider supported by Render.
2. In Render, choose **New** → **Blueprint** and select the project repository.
3. Render reads `render.yaml` to install dependencies, start Streamlit, and check `/_stcore/health`.
4. Complete the prompted secret environment variables. Keep them private and do not commit them to the repository.

### 3. Configure Google sign-in

1. In Google Cloud Console, create or select an OAuth client for a web application.
2. Add the Render service callback URL to **Authorized redirect URIs**:

   ```text
   https://<your-service>.onrender.com/oauth2callback
   ```

3. Set `GOOGLE_REDIRECT_URI` in Render to that exact URL.
4. Add the Google OAuth client ID and client secret to Render as `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET`.
5. Set `GOOGLE_COOKIE_SECRET` to a long, random secret.
6. Set `GOOGLE_SERVER_METADATA_URL` to:

   ```text
   https://accounts.google.com/.well-known/openid-configuration
   ```

7. Save the environment variables and redeploy the service if Render does not deploy automatically.

### Render environment variables

- `MONGO_URI` — MongoDB Atlas connection string.
- `GOOGLE_REDIRECT_URI` — Render URL ending in `/oauth2callback`.
- `GOOGLE_COOKIE_SECRET` — Long, random secret used for authentication cookies.
- `GOOGLE_CLIENT_ID` — Google OAuth client ID.
- `GOOGLE_CLIENT_SECRET` — Google OAuth client secret.
- `GOOGLE_SERVER_METADATA_URL` — Google OpenID Connect metadata URL.
- `MUSICO_ENV` — Set to `production`.
- `MUSICO_DEV_AUTH_BYPASS` — Set to `0`.

## Project tree

```text
Musico/
├── app.py
├── run.py
├── render.yaml
├── requirements.txt
├── style.css
├── .env.example
├── backend/
│   ├── __init__.py
│   ├── auth.py
│   ├── config.py
│   ├── database.py
│   ├── env_config.py
│   ├── features.py
│   ├── library.py
│   ├── local_storage.py
│   ├── music.py
│   ├── navigation.py
│   ├── components/
│   │   ├── __init__.py
│   │   └── playlist_actions.py
│   └── pages/
│       ├── __init__.py
│       ├── album_detail.py
│       ├── artist_detail.py
│       ├── catalog_results.py
│       ├── home.py
│       ├── library.py
│       ├── player.py
│       └── playlist_detail.py
└── .gitignore
```

- `app.py` — Streamlit app entry point and page setup.
- `run.py` — Loads environment settings and launches Streamlit.
- `backend/` — Authentication, music search, data storage, and app pages.
- `style.css` — App layout and visual styles.
- `requirements.txt` — Python packages needed to run the app.
- `render.yaml` — Render service configuration.
