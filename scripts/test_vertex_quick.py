# -*- coding: utf-8 -*-
import os, sys, json
from pathlib import Path
from google import genai
from google.genai import types

SCRIPT_DIR = Path("madhav-kalkiram-bhagavat-ji/scripts").resolve()
KEY_FILE = SCRIPT_DIR / "gcp_vertexai_key.json"
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(KEY_FILE)

client = genai.Client(vertexai=True, project="gcv1-505014", location="us-central1")
print("Client initialized. Testing simple generate_content...")
resp = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Hello, reply with pong in JSON: {\"reply\": \"pong\"}",
    config=types.GenerateContentConfig(response_mime_type="application/json")
)
print("Response:", resp.text)
