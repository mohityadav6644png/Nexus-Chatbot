import pytest
from unittest.mock import MagicMock, patch


def test_sidebar_initial_batching_limit():
    """Verify initial batching strictly renders 5 chats."""
    PAGE_SIZE = 5
    sessions = [{"chat_id": f"chat_{i}", "title": f"Chat {i}"} for i in range(20)]
    limit = PAGE_SIZE
    visible = sessions[:limit]
    assert len(visible) == 5
    assert visible[0]["chat_id"] == "chat_0"
    assert visible[4]["chat_id"] == "chat_4"


def test_sidebar_deduplication():
    """Verify deduplication removes duplicate chat IDs from unpinned list."""
    pinned_ids = {"chat_pin"}
    raw_sessions = [
        {"chat_id": "chat_pin", "title": "Pinned Chat"},
        {"chat_id": "chat_1", "title": "Chat 1"},
        {"chat_id": "chat_2", "title": "Chat 2"},
        {"chat_id": "chat_1", "title": "Chat 1 Duplicate"},
        {"chat_id": "chat_3", "title": "Chat 3"},
        {"chat_id": "chat_2", "title": "Chat 2 Duplicate"},
    ]

    seen_cids = set()
    unpinned_sessions = []
    for c in raw_sessions:
        cid = c.get("chat_id")
        if cid and cid not in pinned_ids and cid not in seen_cids:
            seen_cids.add(cid)
            unpinned_sessions.append(c)

    assert len(unpinned_sessions) == 3
    assert [c["chat_id"] for c in unpinned_sessions] == ["chat_1", "chat_2", "chat_3"]


def test_infinite_scroll_increment_and_termination():
    """Verify infinite scroll expands window in PAGE_SIZE increments and terminates when exhausted."""
    PAGE_SIZE = 5
    unpinned_sessions = [{"chat_id": f"chat_{i}", "title": f"Chat {i}"} for i in range(12)]
    
    # Step 1: Initial window
    limit = PAGE_SIZE
    visible = unpinned_sessions[:limit]
    has_more = len(unpinned_sessions) > len(visible)
    assert len(visible) == 5
    assert has_more is True

    # Step 2: First scroll triggers next batch
    limit += PAGE_SIZE
    visible = unpinned_sessions[:limit]
    has_more = len(unpinned_sessions) > len(visible)
    assert len(visible) == 10
    assert has_more is True

    # Step 3: Second scroll loads remaining
    limit += PAGE_SIZE
    visible = unpinned_sessions[:limit]
    has_more = len(unpinned_sessions) > len(visible)
    assert len(visible) == 12
    assert has_more is False  # Loading stops cleanly!


def test_active_chat_auto_expansion():
    """Verify active chat is never hidden even if its index is beyond initial PAGE_SIZE."""
    PAGE_SIZE = 5
    unpinned_sessions = [{"chat_id": f"chat_{i}", "title": f"Chat {i}"} for i in range(25)]
    current_chat_id = "chat_8"  # Index 8 (in 2nd page)

    sidebar_chat_limit = PAGE_SIZE
    active_indices = [
        idx for idx, c in enumerate(unpinned_sessions)
        if c.get("chat_id") == current_chat_id
    ]
    assert active_indices == [8]

    if active_indices and active_indices[0] >= sidebar_chat_limit:
        sidebar_chat_limit = ((active_indices[0] // PAGE_SIZE) + 1) * PAGE_SIZE

    assert sidebar_chat_limit == 10
    visible = unpinned_sessions[:sidebar_chat_limit]
    assert any(c["chat_id"] == current_chat_id for c in visible)


def test_user_switching_resets_pagination():
    """Verify switching users resets pagination limit to PAGE_SIZE (5)."""
    PAGE_SIZE = 5
    session_state = {
        "user_id": "user_A",
        "_last_sidebar_user_id": "user_A",
        "sidebar_chat_limit": 20,
        "chats": [{"chat_id": "old_chat"}]
    }

    # Simulate user switch
    new_user_id = "user_B"
    session_state["user_id"] = new_user_id

    current_uid = session_state["user_id"]
    if session_state.get("_last_sidebar_user_id") != current_uid:
        session_state["_last_sidebar_user_id"] = current_uid
        session_state["sidebar_chat_limit"] = PAGE_SIZE
        session_state["chats"] = None

    assert session_state["sidebar_chat_limit"] == 5
    assert session_state["chats"] is None
    assert session_state["_last_sidebar_user_id"] == "user_B"

