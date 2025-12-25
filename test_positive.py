# tests/test_positive.py

from config import BASE_URL 
from endpoints import TODO_1, POSTS, POST_1

positive_tests = [
    {
        "name": "Get TODO #1",
        "method": "GET",
        "url": BASE_URL + TODO_1,
        "expected_status": 200,
        "schema": {
            "userId": int,
            "id": int,
            "title": str,
            "completed": bool
        },
        "payload": None,
        "headers": None,
        "tags": ["smoke", "positive", "todos"]
    },

    {
        "name": "Create new post",
        "method": "POST",
        "url": BASE_URL + POSTS,
        "expected_status": 201,
        "schema": {
            "title": str,
            "body": str,
            "userId": int,
            "id": int
        },
        "payload": {
            "title": "QA Automation Test",
            "body": "Learning how to automate POST requests",
            "userId": 1
        },
        "headers": {
            "Content-Type": "application/json"
        },
        "tags": ["smoke", "positive", "posts"]
    },

    {
        "name": "Update post #1",
        "method": "PUT",
        "url": BASE_URL + POST_1,
        "expected_status": 200,
        "schema": {
            "id": int,
            "title": str,
            "body": str,
            "userId": int
        },
        "payload": {
            "id": 1,
            "title": "Updated title",
            "body": "Updated body",
            "userId": 1
        },
        "headers": {
            "Content-Type": "application/json"
        },
        "tags": ["smoke", "positive", "posts"]
    },

    {
        "name": "Delete post #1",
        "method": "DELETE",
        "url": BASE_URL + POST_1,
        "expected_status": 200,
        "schema": None,
        "payload": None,
        "headers": None,
        "tags": ["smoke", "positive", "posts"]
    },
]

