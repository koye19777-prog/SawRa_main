# All-in-One Vault (starter project)

A starter Android + self-hostable backend project.

## Architecture
- Android UI: Python + Kivy
- API: FastAPI
- Database: PostgreSQL
- Transport: HTTPS (configure a reverse proxy before exposing the API)
- Vault content: encrypted on the phone with AES-256-GCM before upload
- Password-derived encryption key: PBKDF2-HMAC-SHA256 (starter default: 600,000 iterations)
- Server stores ciphertext only; it cannot read vault entries.

## Important status
This is a development starter, **not a production-ready security product** and no APK has been built or signed yet. Do not put real passwords, financial records, identity documents, or other critical information into it until it has been independently security-reviewed and deployed behind HTTPS.

## Project layout
- `backend/` FastAPI service and PostgreSQL schema
- `mobile/` Kivy app
- `docker-compose.yml` local development database + API

## Run the backend locally
1. Install Docker Desktop / Docker Engine.
2. Copy `.env.example` to `.env` and replace `CHANGE_ME...` with a long random secret.
3. From this folder run:
   ```bash
   docker compose up --build
   ```
4. API health check: `http://127.0.0.1:8000/health`
5. Interactive API docs: `http://127.0.0.1:8000/docs`

For production, use a VPS, a domain name, HTTPS (for example Caddy or Nginx + Let's Encrypt), firewall rules, automatic security updates, encrypted backups, and monitoring. Never expose PostgreSQL directly to the internet.

## Mobile development
The Kivy app is a starter UI. To run on a desktop for development:
```bash
cd mobile
python -m venv .venv
# activate the venv
pip install -r requirements.txt
python main.py
```
Set the API base URL in the app to your HTTPS API URL once deployed. `http://10.0.2.2:8000` is commonly used by the Android emulator to reach a host machine, but use your own setup's address as appropriate.

## Build an Android APK
Buildozer is easiest on Linux (or WSL2 with a supported Linux environment):
```bash
cd mobile
pip install buildozer
buildozer android debug
```
Review `buildozer.spec` before building. The resulting debug APK is not suitable for public distribution. For release, configure signing securely and build a signed release APK.

## Security design notes
- The app encrypts the complete vault JSON locally before sending it to the API.
- The server stores a per-user opaque encrypted blob and does not receive the decryption key.
- The master password is not recoverable. If it is lost, encrypted vault contents cannot be decrypted.
- The starter app keeps the token and local data in a simple development location. Before real use, move secrets to Android Keystore-backed secure storage, add biometric unlock, device/session management, rate limiting, account recovery policy, audit logging, and tested encrypted backups.
- Use unique, strong master passwords. Never reuse your email or social-media password.
