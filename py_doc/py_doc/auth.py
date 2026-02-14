import streamlit as st
import os


USERS_FILE = "users.txt" 


def load_users():
    """Load all users from the text file into a dictionary."""
    users = {}
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        parts = line.split('|')


                        if len(parts) >= 3: 
                            name, username, password, *_ = parts
                            users[username] = {
                                'name': name,
                                'username': username,
                                'password': password 
                            }
        except Exception as e:
            st.error(f"Error loading users data: {str(e)}")
    return users

def save_user(name, username, password):
    """Save a new user to the text file."""
    users = load_users()
    
    if username in users:
        return False, "Username already exists! Please choose a different one."
    
    try:
        with open(USERS_FILE, 'a', encoding='utf-8') as f:
            f.write(f"{name}|{username}|{password}|\n")
        return True, "Account created successfully! You can now log in."
    except Exception as e:
        return False, f"Error saving user: {str(e)}"

def verify_login(username, password):
    """Verify username and plain text password."""
    users = load_users()
    
    if username not in users:
        return False, "Login failed: Username not found."
    

    if users[username]['password'] == password:
        return True, users[username]['name'] 
    else:
        return False, "Login failed: Incorrect password."


def show_main_app_content():
    """The content displayed after successful login."""
    st.title(f"👋 Welcome, {st.session_state.name}!")
    st.subheader("Your Secure Dashboard")
    
    st.write("This is the main application content, only visible to logged-in users.")
    st.info(f"You are logged in as **{st.session_state.username}**.")

    st.markdown("---")
    
    
    if st.button("🚪 Logout", key="logout_button", type="secondary"):
        st.session_state.logged_in = False
        st.session_state.username = None
        st.session_state.name = None
        st.info("You have been logged out.")
        st.rerun()

def show_login_page():
    """Display the combined Login and Sign Up interface."""
    st.title("🔐 User Authentication")
    st.caption("Simple login/signup using plain text file storage.")
    st.markdown("---")

    
    if st.session_state.get("signup_flash"):
        st.success(st.session_state.signup_flash)
        st.session_state.signup_flash = None

    
    if st.session_state.get("signup_reset"):
        for key in ("signup_name", "signup_username", "signup_password", "signup_confirm"):
            st.session_state[key] = ""
        st.session_state.signup_reset = False
    
    tab1, tab2 = st.tabs(["➡️ Login", "📝 Sign Up"])
    
    
    with tab1:
        st.subheader("Existing User Login")
        with st.form("login_form"):
            login_username = st.text_input("Username", key="login_username")
            login_password = st.text_input("Password", type="password", key="login_password")
            
            if st.form_submit_button("Log In", type="primary", use_container_width=True):
                if login_username and login_password:
                    success, message_or_name = verify_login(login_username, login_password)
                    if success:
                        st.session_state.logged_in = True
                        st.session_state.username = login_username
                        st.session_state.name = message_or_name
                        st.success(f"Welcome back, {message_or_name}!")
                        st.rerun()
                    else:
                        st.error(message_or_name)
                else:
                    st.warning("Please enter both username and password!")
    

    with tab2:
        st.subheader("Create New Account")
        with st.form("signup_form"):
            signup_name = st.text_input("Full Name", key="signup_name")
            signup_username = st.text_input("Username", key="signup_username")
            signup_password = st.text_input("Password", type="password", key="signup_password")
            signup_confirm = st.text_input("Confirm Password", type="password", key="signup_confirm")
            
            if st.form_submit_button("Create Account", type="primary", use_container_width=True):
                if signup_name and signup_username and signup_password and signup_confirm:
                    if signup_password != signup_confirm:
                        st.error("Passwords do not match!")
                    elif len(signup_password) < 6: 
                        st.warning("Password must be at least **6 characters** long!")
                    else:
                        success, message = save_user(signup_name, signup_username, signup_password)
                        if success:
                            # Persist a flash message across the rerun and clear fields next render
                            st.session_state.signup_flash = message
                            st.session_state.signup_reset = True
                            st.rerun()
                        else:
                            st.error(message)
                else:
                    st.warning("Please fill in all required fields!")



def main():
    """Run the Streamlit application."""
    # Initialize session state variables
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'username' not in st.session_state:
        st.session_state.username = None
    if 'name' not in st.session_state:
        st.session_state.name = None

    if st.session_state.logged_in:
        show_main_app_content()
    else:
        show_login_page()

if __name__ == '__main__':
    main()