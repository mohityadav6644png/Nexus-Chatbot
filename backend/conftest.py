import asyncio
import os
import sys
import uuid
import pytest
from motor.motor_asyncio import AsyncIOMotorClient

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

import database

TEST_DB_NAME = f"test_nexus_{uuid.uuid4().hex[:8]}"

def _ensure_active_client():
    try:
        curr_loop = asyncio.get_running_loop()
    except RuntimeError:
        curr_loop = None

    if curr_loop is not None:
        client_loop = getattr(database.client, "_io_loop", None)
        if client_loop != curr_loop or getattr(client_loop, "_closed", False):
            database.client = AsyncIOMotorClient(database.MONGODB_URL)
            database.db = database.client[TEST_DB_NAME]

def get_fresh_user_collection():
    _ensure_active_client()
    return database.db["users"]

def get_fresh_chat_collection():
    _ensure_active_client()
    return database.db["chats"]

def get_fresh_message_collection():
    _ensure_active_client()
    return database.db["messages"]

def get_fresh_shared_chat_collection():
    _ensure_active_client()
    return database.db["shared_chats"]

def get_fresh_file_collection():
    _ensure_active_client()
    return database.db["files"]

def get_fresh_draft_collection():
    _ensure_active_client()
    return database.db["drafts"]

# Patch all collection getters globally
database.get_user_collection = get_fresh_user_collection
database.get_chat_collection = get_fresh_chat_collection
database.get_message_collection = get_fresh_message_collection
database.get_shared_chat_collection = get_fresh_shared_chat_collection
database.get_file_collection = get_fresh_file_collection
database.get_draft_collection = get_fresh_draft_collection

@pytest.fixture(scope="session", autouse=True)
def cleanup_isolated_test_db():
    yield
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        drop_client = AsyncIOMotorClient(database.MONGODB_URL)
        loop.run_until_complete(drop_client.drop_database(TEST_DB_NAME))
        drop_client.close()
        loop.close()
    except Exception:
        pass
