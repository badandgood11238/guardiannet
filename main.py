import streamlit as st
import sqlite3
import hashlib
import urllib.parse
import webbrowser

# DATABASE

conn = sqlite3.connect("guardiannet.db", check_same_thread=False)
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS users(
    username TEXT PRIMARY KEY,
    password TEXT,
    name TEXT,
    phone TEXT
)
""")

c.execute("""
CREATE TABLE IF NOT EXISTS contacts(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    cname TEXT,
    cphone TEXT
)
""")

conn.commit()

# FUNCTIONS

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def create_user(username, password, name, phone):
    try:
        c.execute(
            "INSERT INTO users VALUES(?,?,?,?)",
            (username, hash_password(password), name, phone)
        )
        conn.commit()
        return True
    except:
        return False

def check_login(username, password):
    c.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, hash_password(password))
    )
    return c.fetchone()

# SESSION

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

# LOGIN / SIGNUP

if not st.session_state.logged_in:

    option = st.radio(
        "Choose",
        ["Login", "Sign Up"]
    )

    if option == "Sign Up":

        st.title("🚨 GuardianNet Sign Up")

        name = st.text_input("Full Name")
        phone = st.text_input("Phone Number")
        username = st.text_input("Username")
        password = st.text_input(
            "Password",
            type="password"
        )

        if st.button("Create Account"):

            if create_user(
                username,
                password,
                name,
                phone
            ):
                st.success(
                    "Account Created Successfully"
                )
            else:
                st.error(
                    "Username Already Exists"
                )

    else:

        st.title("🚨 GuardianNet Login")

        username = st.text_input("Username")
        password = st.text_input(
            "Password",
            type="password"
        )

        if st.button("Login"):

            user = check_login(
                username,
                password
            )

            if user:
                st.session_state.logged_in = True
                st.session_state.username = username
                st.rerun()
            else:
                st.error("Invalid Login")

# HOME

else:

    username = st.session_state.username

    c.execute(
        "SELECT name, phone FROM users WHERE username=?",
        (username,)
    )

    user = c.fetchone()

    st.title("🚨 GuardianNet")

    st.success(
        f"Welcome {user[0]}"
    )

    st.subheader("Add Emergency Contact")

    cname = st.text_input("Contact Name")
    cphone = st.text_input("Contact Phone Number")

    if st.button("Add Contact"):

        c.execute(
            """
            INSERT INTO contacts
            (username,cname,cphone)
            VALUES(?,?,?)
            """,
            (username, cname, cphone)
        )

        conn.commit()

        st.success(
            "Contact Added"
        )

    st.divider()

    st.subheader("Saved Contacts")

    c.execute(
        """
        SELECT id,cname,cphone
        FROM contacts
        WHERE username=?
        """,
        (username,)
    )

    contacts = c.fetchall()

    for contact in contacts:

        col1, col2 = st.columns([4,1])

        with col1:
            st.write(
                f"{contact[1]} - {contact[2]}"
            )

        with col2:

            if st.button(
                "Delete",
                key=f"del_{contact[0]}"
            ):

                c.execute(
                    "DELETE FROM contacts WHERE id=?",
                    (contact[0],)
                )

                conn.commit()

                st.rerun()

    st.divider()

    st.markdown(
        "# 🚨 EMERGENCY"
    )

    if st.button("🚨 SEND ALERT"):

        latitude = 10.7905
        longitude = 79.1378

        maps_link = (
            f"https://maps.google.com/?q="
            f"{latitude},{longitude}"
        )

        c.execute(
            """
            SELECT cname,cphone
            FROM contacts
            WHERE username=?
            """,
            (username,)
        )

        contacts = c.fetchall()

        if len(contacts) == 0:

            st.error(
                "Please add a contact first"
            )

        else:

            for person in contacts:

                message = f"""
🚨 EMERGENCY ALERT 🚨

{user[0]} needs help.

Phone:
{user[1]}

Location:
{maps_link}

Please respond immediately.
"""

                encoded = urllib.parse.quote(
                    message
                )

                url = (
                    f"https://wa.me/"
                    f"{person[1]}"
                    f"?text={encoded}"
                )

                webbrowser.open_new_tab(url)

            st.success(
                "WhatsApp Messages Opened"
            )

    st.divider()

    if st.button("Logout"):

        st.session_state.logged_in = False
        st.session_state.username = ""

        st.rerun()