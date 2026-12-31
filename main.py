import base64
import json
import os
import secrets

import requests
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from kivy.app import App
from kivy.lang import Builder
from kivy.properties import StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.label import Label

KV = """
<VaultRoot>:
    orientation: "vertical"
    padding: "18dp"
    spacing: "10dp"
    Label:
        text: "ALL-IN-ONE VAULT"
        font_size: "22sp"
        bold: True
        size_hint_y: None
        height: "48dp"
    TextInput:
        id: api
        text: root.api_url
        hint_text: "HTTPS API URL"
        multiline: False
        size_hint_y: None
        height: "46dp"
    TextInput:
        id: email
        hint_text: "Email"
        multiline: False
        size_hint_y: None
        height: "46dp"
    TextInput:
        id: password
        hint_text: "Master password (12+ characters)"
        password: True
        multiline: False
        size_hint_y: None
        height: "46dp"
    BoxLayout:
        size_hint_y: None
        height: "46dp"
        spacing: "8dp"
        Button:
            text: "Create account"
            on_release: root.authenticate("register")
        Button:
            text: "Login"
            on_release: root.authenticate("login")
    Label:
        text: "Vault item"
        size_hint_y: None
        height: "28dp"
    TextInput:
        id: title
        hint_text: "Title (e.g. Passport details)"
        multiline: False
        size_hint_y: None
        height: "46dp"
    TextInput:
        id: category
        hint_text: "Category (Note / Document / Account / Finance...)"
        multiline: False
        size_hint_y: None
        height: "46dp"
    TextInput:
        id: body
        hint_text: "Sensitive details or note"
        size_hint_y: 1
    BoxLayout:
        size_hint_y: None
        height: "48dp"
        spacing: "8dp"
        Button:
            text: "Save encrypted to server"
            on_release: root.save_item()
        Button:
            text: "Load from server"
            on_release: root.load_items()
    Label:
        text: root.status
        size_hint_y: None
        height: "54dp"
        text_size: self.width, None
"""


class VaultRoot(BoxLayout):
    api_url = StringProperty("http://10.0.2.2:8000")
    status = StringProperty("Create an account or log in. Use HTTPS for real deployments.")
    token = None
    key = None
    items = []

    def notify(self, message):
        self.status = message

    def derive_key(self, password, salt):
        kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32,
                         salt=salt, iterations=600_000)
        return kdf.derive(password.encode("utf-8"))

    def authenticate(self, mode):
        api = self.ids.api.text.strip().rstrip("/")
        email = self.ids.email.text.strip().lower()
        password = self.ids.password.text
        if not api.startswith("https://") and "10.0.2.2" not in api and "127.0.0.1" not in api:
            return self.notify("Use HTTPS except for local development.")
        if not email or len(password) < 12:
            return self.notify("Enter email and a master password of at least 12 characters.")
        try:
            if mode == "register":
                salt = secrets.token_bytes(16)
                payload = {"email": email, "password": password,
                           "salt": base64.b64encode(salt).decode("ascii")}
                response = requests.post(api + "/auth/register", json=payload, timeout=15)
            else:
                response = requests.post(api + "/auth/login",
                                         json={"email": email, "password": password}, timeout=15)
            response.raise_for_status()
            data = response.json()
            self.token = data["access_token"]
            self.key = self.derive_key(password, base64.b64decode(data["salt"]))
            self.api_url = api
            self.notify("Signed in. Your vault key is derived locally on this device.")
            self.load_items()
        except Exception as exc:
            self.notify("Authentication failed: " + str(exc))

    def headers(self):
        return {"Authorization": "Bearer " + self.token}

    def encrypt(self, data):
        nonce = os.urandom(12)
        ciphertext = AESGCM(self.key).encrypt(nonce, json.dumps(data).encode("utf-8"), None)
        return base64.b64encode(nonce + ciphertext).decode("ascii")

    def decrypt(self, encoded):
        raw = base64.b64decode(encoded)
        nonce, ciphertext = raw[:12], raw[12:]
        plain = AESGCM(self.key).decrypt(nonce, ciphertext, None)
        return json.loads(plain.decode("utf-8"))

    def save_item(self):
        if not self.token or not self.key:
            return self.notify("Please log in first.")
        title = self.ids.title.text.strip()
        body = self.ids.body.text
        category = self.ids.category.text.strip() or "General"
        if not title or not body:
            return self.notify("Enter a title and some content.")
        self.items.append({"title": title, "category": category, "body": body})
        try:
            encoded = self.encrypt(self.items)
            r = requests.put(self.api_url + "/vault", json={"ciphertext_b64": encoded},
                             headers=self.headers(), timeout=20)
            r.raise_for_status()
            self.ids.title.text = ""
            self.ids.body.text = ""
            self.notify("Encrypted vault saved to your server.")
        except Exception as exc:
            self.items.pop()
            self.notify("Save failed: " + str(exc))

    def load_items(self):
        if not self.token or not self.key:
            return self.notify("Please log in first.")
        try:
            r = requests.get(self.api_url + "/vault", headers=self.headers(), timeout=20)
            r.raise_for_status()
            encoded = r.json().get("ciphertext_b64")
            self.items = [] if not encoded else self.decrypt(encoded)
            self.notify("Loaded " + str(len(self.items)) + " vault item(s). Add a new item to update the vault.")
        except Exception as exc:
            self.notify("Load failed or decryption failed: " + str(exc))


class AllInOneVaultApp(App):
    def build(self):
        Builder.load_string(KV)
        return VaultRoot()


if __name__ == "__main__":
    AllInOneVaultApp().run()
