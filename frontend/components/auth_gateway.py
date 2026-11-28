"""Authentication Gateway Component - Login, Register, Verify OTP, Password Reset, and Google OAuth."""
import os
import time
import base64
import streamlit as st
from theme import apply_auth_card_theme


def render_auth_gateway(
    backend_online: bool,
    api_user_login,
    api_user_register,
    api_verify_email,
    api_resend_otp,
    api_forgot_password,
    api_reset_password,
    api_google_auth,
    api_get_google_oauth_url,
    api_google_oauth_callback,
    save_tab_session,
    remove_tab_session,
    make_session_id,
    assets_dir: str
):
    """Render the full Glassmorphism Auth Gateway when user is not authenticated."""
    # 1. Check Google OAuth Callback parameters (?code=... or ?error=...)
    oauth_code = st.query_params.get("code")
    oauth_error = st.query_params.get("error")

    if oauth_error:
        st.toast(f"Google Sign-In: {oauth_error}", icon="ℹ️")
        try:
            st.query_params.clear()
        except Exception:
            pass

    if oauth_code and not st.session_state.get("is_authenticated"):
        with st.spinner("Connecting with Google and verifying your account..."):
            res = api_google_oauth_callback(oauth_code, "http://localhost:8501")
        if res.get("success"):
            token_data = res["data"]
            auth_token = token_data["access_token"]
            user_info = token_data["user"]
            u_full = user_info.get("name", "Google User")
            parts = u_full.split(" ", 1)
            u_first = parts[0]
            u_surname = parts[1] if len(parts) > 1 else ""

            st.session_state.is_authenticated = True
            st.session_state.auth_token = auth_token
            st.session_state.user_id = user_info["id"]
            st.session_state.user_email = user_info["email"]
            st.session_state.user_full_name = u_full
            st.session_state.user_first_name = u_first
            st.session_state.user_surname = u_surname
            st.session_state.is_email_verified = True

            sid = make_session_id(user_info["id"], auth_token)
            try:
                st.query_params.clear()
            except Exception:
                pass
            st.query_params["sid"] = sid
            save_tab_session(sid, {
                "auth_token": auth_token,
                "user_id": user_info["id"],
                "user_email": user_info["email"],
                "user_full_name": u_full,
                "user_first_name": u_first,
                "user_surname": u_surname,
                "is_email_verified": True
            })
            st.success(f"Google Sign-In successful! Welcome, {u_first}.")
            time.sleep(0.4)
            st.rerun()
        else:
            try:
                st.query_params.clear()
            except Exception:
                pass
            st.error(f"Google Sign-In failed: {res.get('error')}")

    # 2. Prepare Mountain Background Image
    bg_mountain_path = os.path.join(assets_dir, "login_mountain_bg.jpg")
    if not os.path.exists(bg_mountain_path):
        bg_mountain_path = os.path.join(assets_dir, "glass_mountain_bg.jpg")
    mountain_b64 = ""
    if os.path.exists(bg_mountain_path):
        try:
            with open(bg_mountain_path, "rb") as f:
                mountain_b64 = f"data:image/jpeg;base64,{base64.b64encode(f.read()).decode()}"
        except Exception:
            pass

    auth_mode = st.session_state.get("auth_mode", "login")
    if auth_mode not in ["login", "register", "verify", "forgot", "google_auth"]:
        auth_mode = "login"

    # 3. Inject Glassmorphism Auth Theme CSS (No black background on buttons)
    apply_auth_card_theme(mountain_b64)

    # 4. Offline notification banner if backend is down
    if not backend_online:
        st.warning("⚠️ Backend server is offline. Please launch FastAPI on port 8000.")

    # ---------------------------------------------------------
    # VIEW 1: LOGIN (Sign In)
    # ---------------------------------------------------------
    if auth_mode == "login":
        st.markdown('<h1 class="glass-title">SIGN IN</h1>', unsafe_allow_html=True)
        st.markdown('<div class="glass-subtitle">Access your cyber assistant</div>', unsafe_allow_html=True)

        login_email = st.text_input("Email", key="auth_login_email", placeholder="Email address", label_visibility="collapsed")
        login_password = st.text_input("Password", type="password", key="auth_login_password", placeholder="Password", label_visibility="collapsed")

        # Remember me checkbox & Forgot Password link row
        c_rem, c_fgt = st.columns([0.55, 0.45])
        with c_rem:
            remember_me = st.checkbox("Remember me", value=True, key="chk_remember_me")
        with c_fgt:
            if st.button("Forgot Password?", key="btn_goto_forgot"):
                st.session_state.auth_mode = "forgot"
                st.rerun()

        # Primary Action: SIGN IN
        if st.button("SIGN IN", key="btn_glass_login", width="stretch", disabled=not backend_online):
            if not login_email.strip() or not login_password.strip():
                st.error("Please enter both email and password.")
            else:
                with st.spinner("Authenticating..."):
                    res = api_user_login(login_email.strip(), login_password)
                if res["success"]:
                    token_data = res["data"]
                    auth_token = token_data["access_token"]
                    user_info = token_data["user"]

                    u_full = user_info.get("name", "User")
                    parts = u_full.split(" ", 1)
                    u_first = parts[0]
                    u_surname = parts[1] if len(parts) > 1 else ""

                    st.session_state.is_authenticated = True
                    st.session_state.auth_token = auth_token
                    st.session_state.user_id = user_info["id"]
                    st.session_state.user_email = user_info["email"]
                    st.session_state.user_full_name = u_full
                    st.session_state.user_first_name = u_first
                    st.session_state.user_surname = u_surname
                    st.session_state.is_email_verified = user_info.get("is_email_verified", True)

                    sid = make_session_id(user_info["id"], auth_token)
                    st.query_params["sid"] = sid
                    save_tab_session(sid, {
                        "auth_token": auth_token,
                        "user_id": user_info["id"],
                        "user_email": user_info["email"],
                        "user_full_name": u_full,
                        "user_first_name": u_first,
                        "user_surname": u_surname,
                        "is_email_verified": user_info.get("is_email_verified", True)
                    })

                    st.success(f"Welcome back, {u_first}!")
                    time.sleep(0.3)
                    st.rerun()
                else:
                    st.error(f"❌ {res['error']}")

        # Row: Don't have an Account? Register (Sign Up)
        c_acc, c_reg = st.columns([0.65, 0.35])
        with c_acc:
            st.markdown("<span style='color: rgba(255, 255, 255, 0.80); font-size: 0.83rem;'>Don't have an Account?</span>", unsafe_allow_html=True)
        with c_reg:
            if st.button("Register", key="btn_goto_register"):
                st.session_state.auth_mode = "register"
                st.rerun()

        # OR LOGIN WITH Divider
        st.markdown('''
            <div style="display: flex; align-items: center; margin: 16px 0 12px 0;">
                <span style="flex: 1; border-bottom: 1px solid rgba(255, 255, 255, 0.20);"></span>
                <span style="padding: 0 10px; font-size: 0.70rem; font-weight: 600; color: rgba(255, 255, 255, 0.70); letter-spacing: 1.2px; text-transform: uppercase;">OR LOGIN WITH</span>
                <span style="flex: 1; border-bottom: 1px solid rgba(255, 255, 255, 0.20);"></span>
            </div>
        ''', unsafe_allow_html=True)

        # Real Google OAuth Button (Full width with authentic 4-color Google G icon)
        oauth_data = api_get_google_oauth_url("http://localhost:8501")
        google_oauth_url = oauth_data.get("data", {}).get("oauth_url", "https://accounts.google.com/o/oauth2/v2/auth?prompt=select_account")

        st.markdown(f'''
            <a href="{google_oauth_url}" target="_self" class="chatgpt-google-btn-link" title="Sign in with your Google account">
                <div class="chatgpt-google-btn">
                    <svg style="width: 20px; height: 20px; flex-shrink: 0;" viewBox="0 0 24 24">
                        <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
                        <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
                        <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.06H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.94l2.85-2.22.81-.63z"/>
                        <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.06l3.66 2.84c.87-2.6 3.3-4.52 6.16-4.52z"/>
                    </svg>
                    <span>Continue with Google</span>
                </div>
            </a>
        ''', unsafe_allow_html=True)

        # Quick Account Chooser / Switch Account Option
        if st.button("🌐 Choose or Switch Google Account", key="btn_choose_google_acc"):
            st.session_state.auth_mode = "google_auth"
            st.rerun()

        # Guest Access Option
        if st.button("⚡ Continue as Guest", key="btn_glass_guest"):
            try:
                cur_sid = st.query_params.get("sid", "")
                if cur_sid:
                    remove_tab_session(cur_sid)
                st.query_params.clear()
            except Exception:
                pass
            st.session_state.is_authenticated = True
            st.session_state.auth_token = None
            st.session_state.user_id = "guest_user"
            st.session_state.user_email = "guest@chatgpt.local"
            st.session_state.user_full_name = "Guest Explorer"
            st.session_state.user_first_name = "Guest"
            st.session_state.user_surname = "User"
            st.session_state.is_email_verified = True
            st.rerun()

    # ---------------------------------------------------------
    # VIEW 2: REGISTER (Sign Up)
    # ---------------------------------------------------------
    elif auth_mode == "register":
        st.markdown('<h1 class="glass-title">SIGN UP</h1>', unsafe_allow_html=True)
        st.markdown('<div class="glass-subtitle">Create your new account</div>', unsafe_allow_html=True)

        reg_name = st.text_input("Full Name", key="auth_reg_name", placeholder="Full Name", label_visibility="collapsed")
        reg_email = st.text_input("Email", key="auth_reg_email", placeholder="Email", label_visibility="collapsed")
        reg_password = st.text_input("Password", type="password", key="auth_reg_password", placeholder="Password (min 6 characters)", label_visibility="collapsed")

        if st.button("SIGN UP", key="btn_glass_signup", width="stretch", disabled=not backend_online):
            if not reg_name.strip() or not reg_email.strip() or len(reg_password) < 6:
                st.error("Please fill all fields. Password must be at least 6 characters.")
            else:
                with st.spinner("Creating account & sending OTP..."):
                    res = api_user_register(reg_name, reg_email, reg_password)
                if res["success"]:
                    st.session_state._last_registered_email = reg_email.strip()
                    st.session_state.auth_mode = "verify"
                    st.success("🎉 Registration successful! Verification OTP sent to your email.")
                    time.sleep(1.0)
                    st.rerun()
                else:
                    st.error(f"❌ {res['error']}")

        # Secondary Links: Already have account? Sign In
        c_ar1, c_ar2 = st.columns([0.62, 0.38])
        with c_ar1:
            st.markdown("<span style='color: rgba(255, 255, 255, 0.82); font-size: 0.83rem;'>Already have an account?</span>", unsafe_allow_html=True)
        with c_ar2:
            if st.button("Sign In", key="btn_reg_goto_login"):
                st.session_state.auth_mode = "login"
                st.rerun()

        # OR SIGN UP WITH Divider
        st.markdown('''
            <div style="display: flex; align-items: center; margin: 16px 0 12px 0;">
                <span style="flex: 1; border-bottom: 1px solid rgba(255, 255, 255, 0.20);"></span>
                <span style="padding: 0 10px; font-size: 0.70rem; font-weight: 600; color: rgba(255, 255, 255, 0.70); letter-spacing: 1.2px; text-transform: uppercase;">OR SIGN UP WITH</span>
                <span style="flex: 1; border-bottom: 1px solid rgba(255, 255, 255, 0.20);"></span>
            </div>
        ''', unsafe_allow_html=True)

        # Real Google OAuth Button
        oauth_data = api_get_google_oauth_url("http://localhost:8501")
        google_oauth_url = oauth_data.get("data", {}).get("oauth_url", "https://accounts.google.com/o/oauth2/v2/auth?prompt=select_account")

        st.markdown(f'''
            <a href="{google_oauth_url}" target="_self" class="chatgpt-google-btn-link" title="Sign up with your Google account">
                <div class="chatgpt-google-btn">
                    <svg style="width: 20px; height: 20px; flex-shrink: 0;" viewBox="0 0 24 24">
                        <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
                        <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
                        <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.06H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.94l2.85-2.22.81-.63z"/>
                        <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.06l3.66 2.84c.87-2.6 3.3-4.52 6.16-4.52z"/>
                    </svg>
                    <span>Continue with Google</span>
                </div>
            </a>
        ''', unsafe_allow_html=True)

        if st.button("🌐 Choose or Switch Google Account", key="btn_choose_google_acc_reg"):
            st.session_state.auth_mode = "google_auth"
            st.rerun()

        if st.button("⚡ Continue as Guest", key="btn_glass_guest"):
            try:
                cur_sid = st.query_params.get("sid", "")
                if cur_sid:
                    remove_tab_session(cur_sid)
                st.query_params.clear()
            except Exception:
                pass
            st.session_state.is_authenticated = True
            st.session_state.auth_token = None
            st.session_state.user_id = "guest_user"
            st.session_state.user_email = "guest@chatgpt.local"
            st.session_state.user_full_name = "Guest Explorer"
            st.session_state.user_first_name = "Guest"
            st.session_state.user_surname = "User"
            st.session_state.is_email_verified = True
            st.rerun()

    # ---------------------------------------------------------
    # VIEW 3: OTP VERIFICATION
    # ---------------------------------------------------------
    elif auth_mode == "verify":
        st.markdown('<h1 class="glass-title">VERIFY EMAIL</h1>', unsafe_allow_html=True)
        st.markdown('<div class="glass-subtitle">Enter the 6-digit code sent to your inbox</div>', unsafe_allow_html=True)

        reg_em_default = st.session_state.get("_last_registered_email", "")
        vf_email = st.text_input("Email", value=reg_em_default, key="auth_vf_email", placeholder="Email address", label_visibility="collapsed")
        vf_otp = st.text_input("OTP Code", key="auth_vf_otp", placeholder="Enter 6-digit verification code", label_visibility="collapsed")

        if st.button("VERIFY ACCOUNT", key="btn_glass_verify", width="stretch", disabled=not backend_online):
            if not vf_email.strip() or not vf_otp.strip():
                st.error("Please enter email and verification code.")
            else:
                with st.spinner("Verifying code..."):
                    res = api_verify_email(vf_email.strip(), vf_otp.strip())
                if res["success"]:
                    st.success("🎉 Account verified successfully! You can now sign in.")
                    st.session_state.auth_mode = "login"
                    time.sleep(1.0)
                    st.rerun()
                else:
                    st.error(f"❌ {res['error']}")

        if st.button("Resend Code", key="btn_glass_resend_otp", width="stretch", disabled=not backend_online):
            if not vf_email.strip():
                st.error("Please enter your email to resend code.")
            else:
                with st.spinner("Resending verification code..."):
                    res = api_resend_otp(vf_email.strip())
                if res["success"]:
                    st.info("📨 Verification code re-sent to your email.")
                else:
                    st.error(f"❌ {res['error']}")

        st.markdown("<div style='text-align: center; margin-top: 10px;'>", unsafe_allow_html=True)
        if st.button("← Back to Login", key="btn_vf_back"):
            st.session_state.auth_mode = "login"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    # ---------------------------------------------------------
    # VIEW 4: FORGOT PASSWORD
    # ---------------------------------------------------------
    elif auth_mode == "forgot":
        st.markdown('<h1 class="glass-title">RESET PASSWORD</h1>', unsafe_allow_html=True)
        st.markdown('<div class="glass-subtitle">Enter your email to receive a password reset code</div>', unsafe_allow_html=True)

        fgt_email = st.text_input("Email", key="auth_fgt_email", placeholder="Email address", label_visibility="collapsed")

        if st.button("SEND RESET CODE", key="btn_glass_send_otp", width="stretch", disabled=not backend_online):
            if not fgt_email.strip():
                st.error("Please enter your registered email.")
            else:
                with st.spinner("Sending reset code..."):
                    res = api_forgot_password(fgt_email)
                if res["success"]:
                    st.info("📧 Password reset code sent! Please check your email inbox.")
                else:
                    st.error(f"❌ {res['error']}")

        st.markdown('''
            <div style="display: flex; align-items: center; margin: 16px 0 14px 0;">
                <span style="flex: 1; border-bottom: 1px solid rgba(255, 255, 255, 0.16);"></span>
                <span style="padding: 0 8px; font-size: 0.68rem; color: rgba(255, 255, 255, 0.6); text-transform: uppercase;">ENTER CODE & NEW PASSWORD</span>
                <span style="flex: 1; border-bottom: 1px solid rgba(255, 255, 255, 0.16);"></span>
            </div>
        ''', unsafe_allow_html=True)

        rst_otp = st.text_input("Reset OTP", key="auth_rst_otp", placeholder="Enter 6-digit OTP code", label_visibility="collapsed")
        rst_new_pw = st.text_input("New Password", type="password", key="auth_rst_new_pw", placeholder="New Password (min 6 chars)", label_visibility="collapsed")

        if st.button("UPDATE PASSWORD", key="btn_glass_reset", width="stretch", disabled=not backend_online):
            if not fgt_email.strip() or not rst_otp.strip() or len(rst_new_pw) < 6:
                st.error("Please provide email, OTP, and new password (min 6 chars).")
            else:
                with st.spinner("Updating password..."):
                    res = api_reset_password(fgt_email, rst_otp, rst_new_pw)
                if res["success"]:
                    st.success("✅ Password updated! Please sign in.")
                    st.session_state.auth_mode = "login"
                    time.sleep(1.0)
                    st.rerun()
                else:
                    st.error(f"❌ {res['error']}")

        st.markdown("<div style='text-align: center; margin-top: 10px;'>", unsafe_allow_html=True)
        if st.button("← Back to Login", key="btn_forgot_back"):
            st.session_state.auth_mode = "login"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    # ---------------------------------------------------------
    # VIEW 5: GOOGLE SIGN-IN VIEW (Account Chooser & Real OAuth)
    # ---------------------------------------------------------
    elif auth_mode == "google_auth":
        st.markdown('<h1 class="glass-title" style="letter-spacing: 0.5px; font-size: 1.5rem;">CHOOSE AN ACCOUNT</h1>', unsafe_allow_html=True)
        st.markdown('<div class="glass-subtitle" style="margin-bottom: 16px;">to continue to NEXUS AI</div>', unsafe_allow_html=True)

        oauth_data = api_get_google_oauth_url("http://localhost:8501")
        google_oauth_url = oauth_data.get("data", {}).get("oauth_url", "https://accounts.google.com/o/oauth2/v2/auth?prompt=select_account")

        # Official Google OAuth Button (Triggers Google Consent & Account Chooser)
        st.markdown(f'''
            <a href="{google_oauth_url}" target="_self" class="chatgpt-google-btn-link" title="Open Google Sign-In Window">
                <div class="chatgpt-google-btn" style="height: 46px; box-shadow: 0 4px 16px rgba(0, 0, 0, 0.35);">
                    <svg style="width: 22px; height: 22px; flex-shrink: 0;" viewBox="0 0 24 24">
                        <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
                        <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
                        <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.06H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.94l2.85-2.22.81-.63z"/>
                        <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.06l3.66 2.84c.87-2.6 3.3-4.52 6.16-4.52z"/>
                    </svg>
                    <span>Open Google Account Box</span>
                </div>
            </a>
        ''', unsafe_allow_html=True)

        st.markdown('''
            <div style="display: flex; align-items: center; margin: 14px 0 12px 0;">
                <span style="flex: 1; border-bottom: 1px solid rgba(255, 255, 255, 0.20);"></span>
                <span style="padding: 0 8px; font-size: 0.68rem; font-weight: 600; color: rgba(255, 255, 255, 0.70); letter-spacing: 1.2px; text-transform: uppercase;">SELECT AN ACCOUNT</span>
                <span style="flex: 1; border-bottom: 1px solid rgba(255, 255, 255, 0.20);"></span>
            </div>
        ''', unsafe_allow_html=True)

        # Configured/Saved Google Accounts
        quick_accounts = [
            {"email": "shivkantshrivas71@gmail.com", "name": "Shivkant Shrivas", "initial": "S"},
        ]
        for acc in quick_accounts:
            c_ac1, c_ac2 = st.columns([0.76, 0.24])
            with c_ac1:
                st.markdown(f'''
                    <div style="display: flex; align-items: center; gap: 10px; padding: 6px 10px; background: rgba(255, 255, 255, 0.08); border: 1px solid rgba(255, 255, 255, 0.16); border-radius: 10px;">
                        <div style="width: 28px; height: 28px; border-radius: 50%; background: #4285F4; color: white; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 0.8rem;">{acc['initial']}</div>
                        <div style="overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">
                            <div style="font-weight: 600; font-size: 0.84rem; color: #ffffff;">{acc['name']}</div>
                            <div style="font-size: 0.72rem; color: rgba(255, 255, 255, 0.75);">{acc['email']}</div>
                        </div>
                    </div>
                ''', unsafe_allow_html=True)
            with c_ac2:
                if st.button("Select", key=f"btn_pick_{acc['email']}"):
                    with st.spinner(f"Signing in with {acc['email']}..."):
                        res = api_google_auth(acc["email"], acc["name"])
                    if res["success"]:
                        token_data = res["data"]
                        auth_token = token_data["access_token"]
                        user_info = token_data["user"]
                        u_full = user_info.get("name", acc["name"])
                        parts = u_full.split(" ", 1)
                        u_first = parts[0]
                        u_surname = parts[1] if len(parts) > 1 else ""

                        st.session_state.is_authenticated = True
                        st.session_state.auth_token = auth_token
                        st.session_state.user_id = user_info["id"]
                        st.session_state.user_email = user_info["email"]
                        st.session_state.user_full_name = u_full
                        st.session_state.user_first_name = u_first
                        st.session_state.user_surname = u_surname
                        st.session_state.is_email_verified = True

                        sid = make_session_id(user_info["id"], auth_token)
                        st.query_params["sid"] = sid
                        save_tab_session(sid, {
                            "auth_token": auth_token,
                            "user_id": user_info["id"],
                            "user_email": user_info["email"],
                            "user_full_name": u_full,
                            "user_first_name": u_first,
                            "user_surname": u_surname,
                            "is_email_verified": True
                        })
                        st.success(f"Welcome, {u_first}!")
                        time.sleep(0.3)
                        st.rerun()

        st.markdown('''
            <div style="display: flex; align-items: center; margin: 12px 0 10px 0;">
                <span style="flex: 1; border-bottom: 1px solid rgba(255, 255, 255, 0.16);"></span>
                <span style="padding: 0 6px; font-size: 0.65rem; color: rgba(255, 255, 255, 0.65); text-transform: uppercase;">OR USE ANOTHER ACCOUNT</span>
                <span style="flex: 1; border-bottom: 1px solid rgba(255, 255, 255, 0.16);"></span>
            </div>
        ''', unsafe_allow_html=True)

        g_custom_email = st.text_input("Enter Google Email", key="auth_g_custom_email", placeholder="Enter your Google email", label_visibility="collapsed")
        g_custom_name = st.text_input("Display Name", key="auth_g_custom_name", placeholder="Full Name (optional)", label_visibility="collapsed")

        if st.button("CONTINUE WITH THIS GOOGLE EMAIL", key="btn_glass_confirm_custom_google", width="stretch", disabled=not backend_online):
            if not g_custom_email.strip() or "@" not in g_custom_email:
                st.error("Please enter a valid Google email.")
            else:
                c_name = g_custom_name.strip() or g_custom_email.split("@")[0].capitalize()
                with st.spinner("Authenticating with Google..."):
                    res = api_google_auth(g_custom_email.strip(), c_name)
                if res["success"]:
                    token_data = res["data"]
                    auth_token = token_data["access_token"]
                    user_info = token_data["user"]
                    u_full = user_info.get("name", c_name)
                    parts = u_full.split(" ", 1)
                    u_first = parts[0]
                    u_surname = parts[1] if len(parts) > 1 else ""

                    st.session_state.is_authenticated = True
                    st.session_state.auth_token = auth_token
                    st.session_state.user_id = user_info["id"]
                    st.session_state.user_email = user_info["email"]
                    st.session_state.user_full_name = u_full
                    st.session_state.user_first_name = u_first
                    st.session_state.user_surname = u_surname
                    st.session_state.is_email_verified = True

                    sid = make_session_id(user_info["id"], auth_token)
                    st.query_params["sid"] = sid
                    save_tab_session(sid, {
                        "auth_token": auth_token,
                        "user_id": user_info["id"],
                        "user_email": user_info["email"],
                        "user_full_name": u_full,
                        "user_first_name": u_first,
                        "user_surname": u_surname,
                        "is_email_verified": True
                    })
                    st.success(f"Google Sign-In successful! Welcome, {u_first}.")
                    time.sleep(0.3)
                    st.rerun()
                else:
                    st.error(f"❌ {res['error']}")

        st.markdown("<div style='text-align: center; margin-top: 10px;'>", unsafe_allow_html=True)
        if st.button("← Back to Login", key="btn_google_back"):
            st.session_state.auth_mode = "login"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    # Halt execution so unauthenticated users see only the auth gateway
    st.stop()
