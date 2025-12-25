# tests/test_negative.py

from config import BASE_URL
from endpoints import TODO_1, POST_1, POST_NON_EXISTING


negative_tests = [

    # GET wrong ID
    {
        "name": "Negative — GET wrong ID",
        "method": "GET",
        "url": BASE_URL + POST_NON_EXISTING,
        "expected_status": 404,
        "schema": None,
        "payload": None,
        "headers": None,
        "tags": ["negative"]

    },

    # wrong expected status
    {
        "name": "Negative — Expect wrong status",
        "method": "GET",
        "url": BASE_URL + TODO_1,
        "expected_status": 400,
        "schema": None,
        "payload": None,
        "headers": None,
        "tags": ["negative"]

    },

    # wrong schema
    {
        "name": "Negative — Wrong schema type",
        "method": "GET",
        "url": BASE_URL + TODO_1,
        "expected_status": 200,
        "schema": {
            "title": int  # WRONG TYPE
        },
        "payload": None,
        "headers": None,
        "tags": ["negative"]

    },

    # POST invalid payload
    {
        "name": "Negative — POST invalid payload",
        "method": "POST",
        "url": BASE_URL + TODO_1,
        "expected_status": 400,
        "schema": None,
        "payload": {
            "title": 123,
            "body": None,
            "userId": "abc"
        },
        "headers": {"Content-Type": "application/json"},
        "tags": ["negative"]

    },

    # PUT invalid types
    {
        "name": "Negative — PUT invalid payload types",
        "method": "PUT",
        "url": BASE_URL + POST_1,
        "expected_status": 400,
        "schema": None,
        "payload": {
            "title": 123,
            "body": None,
            "userId": "abc"
        },
        "headers": {"Content-Type": "application/json"},
        "tags": ["negative"]

    },

    # PUT missing required fields 
    {
        "name": "Negative — PUT missing required fields",
        "method": "PUT",
        "url": BASE_URL + POST_1,
        "expected_status": 400,   # Real APIs usually return 400 for missing required fields
        "schema": None,
        "payload": {
            # intentionally missing 'title' and 'body'
            "userId": 1
        },
        "headers": {"Content-Type": "application/json"},
        "tags": ["negative"]

    },


    # PUT non-existing
    {
        "name": "Negative — PUT non-existing item",
        "method": "PUT",
        "url": BASE_URL + POST_NON_EXISTING,
        "expected_status": 404,
        "schema": None,
        "payload": {
            "title": "Updated",
            "body": "Updated",
            "userId": 1
        },
        "headers": {"Content-Type": "application/json"},
        "tags": ["negative"]

    },

    # DELETE non-existing
    {
        "name": "Negative — DELETE non-existing item",
        "method": "DELETE",
        "url": BASE_URL + POST_NON_EXISTING,
        "expected_status": 404,
        "schema": None,
        "payload": None,
        "headers": None,
        "tags": ["negative"]

    },
]
