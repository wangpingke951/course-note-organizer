#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import requests
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_URL = "http://localhost:8000/api/v1"

def test_login():
    try:
        resp = requests.post(
            f"{BASE_URL}/auth/login",
            json={
                "username": "admin",
                "password": "admin"
            }
        )
        print(f"[Login] Status: {resp.status_code}")
        data = resp.json()
        if resp.status_code == 200:
            print(f"   Token: {data.get('access_token', '')[:30]}...")
            return data.get('access_token')
        else:
            print(f"   Response: {data}")
            return None
    except Exception as e:
        print(f"[Login] Failed: {e}")
        return None

def test_records_with_auth(token):
    try:
        resp = requests.get(
            f"{BASE_URL}/records",
            headers={"Authorization": f"Bearer {token}"}
        )
        print(f"\n[Records List] Status: {resp.status_code}")
        data = resp.json()
        if resp.status_code == 200:
            print(f"   Total: {len(data.get('items', []))} records")
        else:
            print(f"   Response: {data}")
    except Exception as e:
        print(f"[Records List] Failed: {e}")

def test_create_record_with_auth(token):
    try:
        resp = requests.post(
            f"{BASE_URL}/records",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "content": "This is a test about Python programming. Python is a high-level programming language.",
                "title": "Python Learning Notes",
                "source_type": "text",
                "tags": ["python", "programming", "test"]
            }
        )
        print(f"\n[Create Record] Status: {resp.status_code}")
        data = resp.json()
        print(f"   Response: {data}")
        return data
    except Exception as e:
        print(f"[Create Record] Failed: {e}")
        return None

def test_parse_screenshot_with_auth(token):
    try:
        resp = requests.post(
            f"{BASE_URL}/parse/screenshot",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "content": "SGVsbG8gV29ybGQh",  # base64 encoded
                "source_type": "screenshot"
            }
        )
        print(f"\n[Parse Screenshot] Status: {resp.status_code}")
        data = resp.json()
        print(f"   Response: {data}")
    except Exception as e:
        print(f"[Parse Screenshot] Failed: {e}")

def test_ai_templates_with_auth(token):
    try:
        resp = requests.get(
            f"{BASE_URL}/ai/templates",
            headers={"Authorization": f"Bearer {token}"}
        )
        print(f"\n[AI Templates] Status: {resp.status_code}")
        data = resp.json()
        print(f"   Response: {data}")
    except Exception as e:
        print(f"[AI Templates] Failed: {e}")

def test_notes_with_auth(token):
    try:
        resp = requests.get(
            f"{BASE_URL}/notes",
            headers={"Authorization": f"Bearer {token}"}
        )
        print(f"\n[Notes List] Status: {resp.status_code}")
        data = resp.json()
        if resp.status_code == 200:
            print(f"   Total: {len(data.get('items', []))} notes")
        else:
            print(f"   Response: {data}")
    except Exception as e:
        print(f"[Notes List] Failed: {e}")

if __name__ == "__main__":
    print("=== Starting Authenticated API Tests ===\n")

    # Step 1: Login and get token
    token = test_login()

    if token:
        # Step 2: Test authenticated endpoints
        test_records_with_auth(token)
        test_notes_with_auth(token)
        test_parse_screenshot_with_auth(token)
        test_ai_templates_with_auth(token)

        # Step 3: Create a test record
        test_create_record_with_auth(token)

    print("\n=== API Tests Complete ===")
