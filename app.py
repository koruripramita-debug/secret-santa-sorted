import streamlit as st
import json
import random
import string
import hashlib
from pathlib import Path
from datetime import date

DATA_FILE = Path("secret_santa_data.json")


# -----------------------------
# DATA MANAGEMENT
# -----------------------------

def load_data():
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text())
        except (json.JSONDecodeError, OSError):
            pass
    return {"groups": {}}


def save_data(data):
    DATA_FILE.write_text(json.dumps(data, indent=4))


def hash_pin(pin):
    return hashlib.sha256(str(pin).encode()).hexdigest()


def generate_group_code():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))


def make_assignments(participants):
    names = [p["name"] for p in participants]

    if len(names) < 3 or len(set(names)) != len(names):
        return None

    receivers = names.copy()

    for _ in range(1000):
        random.shuffle(receivers)
        if all(giver != receiver for giver, receiver in zip(names, receivers)):
            return dict(zip(names, receivers))

    return None


# -----------------------------
# PAGE CONFIGURATION
# -----------------------------

st.set_page_config(
    page_title="Secret Santa, Sorted",
    page_icon="🎅",
    layout="centered"
)


st.markdown("""
<style>
/* Main background */
.stApp {
    background: linear-gradient(135deg, #fff0f3, #ffe4e8);
    color: #38212b;
}

/* Main headings */
.stApp h1 {
    color: #9d174d !important;
    font-weight: 800;
}

.stApp h2, .stApp h3 {
    color: #be123c !important;
}

/* Paragraphs and normal text */
.stApp p,
.stApp li,
.stApp label,
.stApp .stMarkdown,
.stApp [data-testid="stCaptionContainer"] {
    color: #38212b !important;
}

/* Input fields */
.stApp input,
.stApp textarea {
    background-color: #ffffff !important;
    color: #38212b !important;
    border: 1px solid #e5a0b4 !important;
}

/* Buttons */
.stApp .stButton button,
.stApp .stFormSubmitButton button {
    background-color: #c9184a !important;
    color: #ffffff !important;
    border-radius: 12px;
    border: none;
    font-weight: bold;
}

.stApp .stButton button:hover,
.stApp .stFormSubmitButton button:hover {
    background-color: #a4133c !important;
    color: #ffffff !important;
}

/* Sidebar */

/* Sidebar background and all menu text */
[data-testid="stSidebar"] {
    background-color: #251b20 !important;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] label p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] div {
    color: #ffffff !important;
}

/* Sidebar radio buttons */
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    color: #ffffff !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label p {
    color: #ffffff !important;
}

/* Warning and information messages */
.stAlert,
.stAlert p,
.stAlert span {
    color: #ffffff !important;
}

/* Alerts */
.stAlert {
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)


# -----------------------------
# SIDEBAR
# -----------------------------

st.sidebar.title("🎄 Secret Santa")
st.sidebar.caption("Make gifting magical!")

page = st.sidebar.radio(
    "Navigate",
    [
        "Home",
        "Create a Group",
        "Join a Group",
        "Reveal My Secret Santa",
        "Group Organizer"
    ]
)

data = load_data()


# -----------------------------
# HOME
# -----------------------------

if page == "Home":
    st.title("🎅 Secret Santa, Sorted")
    st.subheader("A little magic, wherever your friends are! 🎁")

    st.write("""
    Organize a Secret Santa gift exchange with friends and family,
    even when everyone lives in different cities.

    **How it works:**
    1. An organizer creates a group.
    2. Friends join using a group code.
    3. Everyone adds a private wishlist.
    4. The organizer generates the Secret Santa draw.
    5. Everyone privately reveals their match!
    """)

    st.info("🎁 Minimum 3 participants are required for a draw.")


# -----------------------------
# CREATE A GROUP
# -----------------------------

elif page == "Create a Group":
    st.title("🎁 Create Your Group")

    with st.form("create_group"):
        group_name = st.text_input("Group name")
        organizer = st.text_input("Your name")
        pin = st.text_input("Create organizer PIN", type="password")
        budget = st.number_input("Gift budget (₹)", min_value=1, value=500)
        exchange_date = st.date_input("Gift exchange date", min_value=date.today())
        wishlist = st.text_area("Your wishlist")

        submitted = st.form_submit_button("Create Group 🎄")

    if submitted:
        if not group_name.strip() or not organizer.strip() or not pin.strip():
            st.error("Please fill in all required fields.")
        elif len(pin) < 4:
            st.error("PIN must contain at least 4 characters.")
        else:
            data = load_data()

            code = generate_group_code()
            while code in data["groups"]:
                code = generate_group_code()

            data["groups"][code] = {
                "group_name": group_name.strip(),
                "organizer": organizer.strip(),
                "organizer_pin_hash": hash_pin(pin),
                "budget": budget,
                "exchange_date": str(exchange_date),
                "participants": [
                    {
                        "name": organizer.strip(),
                        "pin_hash": hash_pin(pin),
                        "wishlist": wishlist.strip()
                    }
                ],
                "assignments": None
            }

            save_data(data)

            st.success("Your group has been created!")
            st.code(code)
            st.warning("Save your group code. Share it with your friends!")


# -----------------------------
# JOIN A GROUP
# -----------------------------

elif page == "Join a Group":
    st.title("🎄 Join a Group")

    with st.form("join_group"):
        code = st.text_input("Group code").strip().upper()
        name = st.text_input("Your name")
        pin = st.text_input("Create your personal PIN", type="password")
        wishlist = st.text_area("Your wishlist")

        submitted = st.form_submit_button("Join Group 🎁")

    if submitted:
        data = load_data()
        group = data["groups"].get(code)

        if not group:
            st.error("Group not found. Check the code.")
        elif group["assignments"] is not None:
            st.error("The Secret Santa draw is already complete.")
        elif not name.strip() or not pin.strip():
            st.error("Please enter your name and PIN.")
        elif len(pin) < 4:
            st.error("PIN must contain at least 4 characters.")
        elif any(p["name"].lower() == name.strip().lower()
                 for p in group["participants"]):
            st.error("This name is already registered.")
        else:
            group["participants"].append({
                "name": name.strip(),
                "pin_hash": hash_pin(pin),
                "wishlist": wishlist.strip()
            })

            save_data(data)
            st.success(f"Welcome to {group['group_name']}! 🎉")


# -----------------------------
# REVEAL SECRET SANTA
# -----------------------------

elif page == "Reveal My Secret Santa":
    st.title("🎁 Reveal Your Match")

    with st.form("reveal"):
        code = st.text_input("Group code").strip().upper()
        name = st.text_input("Your registered name")
        pin = st.text_input("Your personal PIN", type="password")

        submitted = st.form_submit_button("Reveal My Secret Santa 🎅")

    if submitted:
        data = load_data()
        group = data["groups"].get(code)

        if not group:
            st.error("Group not found.")
        elif group["assignments"] is None:
            st.warning("The organizer has not generated the draw yet.")
        else:
            person = next(
                (p for p in group["participants"]
                 if p["name"].lower() == name.strip().lower()),
                None
            )

            if person is None or person["pin_hash"] != hash_pin(pin):
                st.error("Incorrect name or PIN.")
            else:
                recipient = group["assignments"].get(person["name"])

                st.balloons()
                st.success("Your Secret Santa match is...")
                st.title(f"🎅 {recipient} 🎁")

                recipient_data = next(
                    p for p in group["participants"]
                    if p["name"] == recipient
                )

                st.markdown("### 💝 Their wishlist")
                st.write(recipient_data["wishlist"] or "No wishlist added.")


# -----------------------------
# ORGANIZER DASHBOARD
# -----------------------------

elif page == "Group Organizer":
    st.title("👑 Organizer Dashboard")

    with st.form("organizer_login"):
        group_code = st.text_input("Group code").strip().upper()
        organizer_pin = st.text_input("Organizer PIN", type="password")
        login = st.form_submit_button("Login")

    if login:
        data = load_data()
        group = data["groups"].get(group_code)

        if group is None:
            st.error("Group not found.")
        elif group["organizer_pin_hash"] != hash_pin(organizer_pin):
            st.error("Incorrect PIN.")
        else:
            st.session_state["organizer_group_code"] = group_code

    authorized_code = st.session_state.get("organizer_group_code")

    if authorized_code:
        data = load_data()
        group = data["groups"].get(authorized_code)

        if group is None:
            st.session_state.pop("organizer_group_code", None)
            st.error("Group no longer exists.")
        else:
            st.success(f"Welcome, {group['organizer']}! 🎄")
            st.markdown(f"### {group['group_name']}")

            col1, col2, col3 = st.columns(3)
            col1.metric("Participants", len(group["participants"]))
            col2.metric("Gift Budget", f"₹{group['budget']}")
            col3.metric("Exchange Date", group["exchange_date"])

            st.markdown("### 👥 Participant List")
            for person in group["participants"]:
                st.write("🎁", person["name"])

            if group["assignments"] is None:
                st.warning("The draw has not been completed.")

                if len(group["participants"]) < 3:
                    st.info("At least 3 participants are required.")
                elif st.button("🎲 Generate Secret Santa Draw"):
                    assignments = make_assignments(group["participants"])

                    if assignments is None:
                        st.error("Could not generate a valid draw.")
                    else:
                        group["assignments"] = assignments
                        save_data(data)
                        st.balloons()
                        st.success("Secret Santa assignments generated!")
                        st.info("Participants can now reveal their matches.")
            else:
                st.success("🎉 The Secret Santa draw is complete!")
                st.write("Assignments remain hidden from the organizer.")

            if st.button("Log out"):
                st.session_state.pop("organizer_group_code", None)
                st.rerun()


# -----------------------------
# FOOTER
# -----------------------------

st.divider()
st.caption("Made with ❤️ and a little Christmas magic 🎄")
