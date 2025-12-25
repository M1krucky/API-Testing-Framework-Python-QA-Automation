import requests
import json

def do_get(url, headers=None):
    try:
        response = requests.get(url, headers=headers)
        try:
            data = response.json()
        except ValueError:
            data = {}
        return response.status_code, data

    except Exception:
        return None, None # Network / transport-level failure: prevent suite crash, return None values so the runner can handle the error gracefully
                          

def do_post(url, payload, headers=None):
    try:
        response = requests.post(url, json=payload, headers=headers)
        try:
            data = response.json()
        except ValueError:
            data = {}
        return response.status_code, data

    except Exception:
        return None, None


def do_put(url, payload, headers=None):
    try:
        response = requests.put(url, json=payload, headers=headers)
        try:
            data = response.json()
        except ValueError:
            data = {}
        return response.status_code, data

    except Exception:
        return None, None


def do_delete(url, headers=None):
    try:
        response = requests.delete(url, headers=headers)
        try:
            data = response.json()
        except ValueError:
            data = {}
        return response.status_code, data

    except Exception:
        return None, None
