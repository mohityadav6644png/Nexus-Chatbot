"""Clipboard & Copy Helper Module for Chat UI.

This module provides dedicated, clean clipboard functionality for the AI Chat interface:
- Copies text (e.g. AI responses, share links) directly to the system clipboard.
- Does NOT print, paste, or display the copied text anywhere in the chat UI.
- Does NOT alter chat history or create new messages.
- Shows a small, unobtrusive "Copied!" confirmation toast to the user.
- Handles cross-browser compatibility (Clipboard API with textarea execCommand fallback).
"""

import json
import streamlit as st
import streamlit.components.v1 as components


def copy_to_clipboard(text: str, message: str = "Copied!") -> None:
    """Copy the given text to the user's system clipboard without modifying the chat UI.
    
    Args:
        text (str): The text content to be copied to the clipboard.
        message (str): Small confirmation text to display in toast. Defaults to "Copied!".
    """
    if not text:
        return

    # Prepare safe JSON string for JavaScript injection
    safe_text_json = json.dumps(text)

    # Invisible JS execution to write strictly to clipboard
    script_html = f"""
    <script>
    (function() {{
        const textToCopy = {safe_text_json};
        let success = false;

        // Method 1: Modern Async Clipboard API on parent window (Streamlit context)
        if (window.parent && window.parent.navigator && window.parent.navigator.clipboard && window.parent.navigator.clipboard.writeText) {{
            window.parent.navigator.clipboard.writeText(textToCopy)
                .then(function() {{ success = true; }})
                .catch(function() {{}});
        }}

        // Method 2: Modern Async Clipboard API on current window
        if (!success && navigator && navigator.clipboard && navigator.clipboard.writeText) {{
            navigator.clipboard.writeText(textToCopy)
                .then(function() {{ success = true; }})
                .catch(function() {{}});
        }}

        // Method 3: Resilient fallback using hidden textarea & execCommand
        try {{
            const targetDoc = (window.parent && window.parent.document) ? window.parent.document : document;
            const ta = targetDoc.createElement('textarea');
            ta.value = textToCopy;
            ta.setAttribute('readonly', '');
            ta.style.position = 'fixed';
            ta.style.top = '-9999px';
            ta.style.left = '-9999px';
            ta.style.opacity = '0';
            targetDoc.body.appendChild(ta);
            ta.focus();
            ta.select();
            targetDoc.execCommand('copy');
            targetDoc.body.removeChild(ta);
        }} catch (err) {{
            try {{
                const localTa = document.createElement('textarea');
                localTa.value = textToCopy;
                localTa.setAttribute('readonly', '');
                localTa.style.position = 'fixed';
                localTa.style.top = '-9999px';
                localTa.style.left = '-9999px';
                localTa.style.opacity = '0';
                document.body.appendChild(localTa);
                localTa.focus();
                localTa.select();
                document.execCommand('copy');
                document.body.removeChild(localTa);
            }} catch (e) {{}}
        }}
    }})();
    </script>
    """

    if hasattr(st, "iframe"):
        st.iframe(script_html, height=1)
    elif hasattr(st, "html"):
        try:
            st.html(script_html, unsafe_allow_javascript=True)
        except TypeError:
            components.html(script_html, height=0, width=0)
    else:
        components.html(script_html, height=0, width=0)

    # Show small, clean confirmation toast as requested
    st.toast(message, icon="📋")
