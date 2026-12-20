import streamlit as st
import random
import string
import hashlib
import hmac
import secrets
from datetime import date
from supabase import create_client

# -----------------------------
# SUPABASE CONNECTION
# -----------------------------
st.set_page_config(
    page_title="Secret Santa, Sorted",
    page_icon="🎅",
    layout="centered"
)

@st.cache_resource
def get_supabase():
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_SECRET_KEY"]
    return create_client(url, key)

try:
    supabase = get_supabase()
except Exception as exc:
    st.error("Database connection failed. Check your Streamlit Secrets.")
    st.stop()


# -----------------------------
# SECURITY HELPERS
# -----------------------------
def hash_pin(pin):
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", str(pin).encode(), salt.encode(), 200_000
    ).hex()
    return f"{salt}${digest}"


def verify_pin(pin, stored_hash):
    try:
        salt, expected = stored_hash.split("$", 1)
        actual = hashlib.pbkdf2_hmac(
            "sha256", str(pin).encode(), salt.encode(), 200_000
        ).hex()
        return hmac.compare_digest(actual, expected)
    except (ValueError, AttributeError):
        return False


def generate_group_code():
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=6))


def get_group(code):
    result = (
        supabase.table("santa_groups")
        .select("*")
        .eq("group_code", code)
        .limit(1)
        .execute()
    )
    return result.data[0] if result.data else None


def get_participants(group_id):
    result = (
        supabase.table("participants")
        .select("*")
        .eq("group_id", group_id)
        .order("created_at")
        .execute()
    )
    return result.data or []


def get_assignments(group_id):
    result = (
        supabase.table("assignments")
        .select("*")
        .eq("group_id", group_id)
        .execute()
    )
    return result.data or []


def make_assignments(participants):
    if len(participants) < 3:
        return None
    giver_ids = [p["id"] for p in participants]
    receiver_ids = giver_ids.copy()
    for _ in range(1000):
        random.shuffle(receiver_ids)
        if all(g != r for g, r in zip(giver_ids, receiver_ids)):
            return list(zip(giver_ids, receiver_ids))
    return None


# -----------------------------
# STYLE
# -----------------------------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #fff0f3, #ffe4e8);
    color: #38212b;
}
.stApp h1 { color: #9d174d !important; font-weight: 800; }
.stApp h2, .stApp h3 { color: #be123c !important; }
.stApp p, .stApp li, .stApp label, .stApp .stMarkdown,
.stApp [data-testid="stCaptionContainer"] { color: #38212b !important; }
.stApp [data-testid="stAlert"] p {
    color: #ffffff !important;
}
.stApp input, .stApp textarea {
    background-color: #ffffff !important;
    color: #38212b !important;
    border: 1px solid #e5a0b4 !important;
}
.stApp .stButton button, .stApp .stFormSubmitButton button {
    background-color: #c9184a !important;
    color: #ffffff !important;
    border-radius: 12px;
    border: none;
    font-weight: bold;
}
.stApp .stButton button:hover, .stApp .stFormSubmitButton button:hover {
    background-color: #a4133c !important;
    color: #ffffff !important;
}
[data-testid="stSidebar"] { background-color: #251b20 !important; }
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2,
[data-testid="stSidebar"] p, [data-testid="stSidebar"] label,
[data-testid="stSidebar"] label p, [data-testid="stSidebar"] span,
[data-testid="stSidebar"] div { color: #ffffff !important; }
.stAlert { border-radius: 12px; }
</style>
""", unsafe_allow_html=True)


# -----------------------------
# SIDEBAR
# -----------------------------
st.sidebar.title("🎄 Secret Santa")
st.sidebar.caption("Make gifting magical!")
page = st.sidebar.radio(
    "Navigate",
    ["Welcome", "Home", "Create a Group", "Join a Group",
     "Reveal My Secret Santa", "Group Organizer"]
)


# -----------------------------
# HOME
# -----------------------------

if page == "Welcome":
    st.markdown(
        """
        <div style="
            background: linear-gradient(135deg, #064e3b, #14532d);
            padding: 60px 20px;
            border-radius: 25px;
            text-align: center;
            border: 2px solid #d4af37;
        ">
        """,
        unsafe_allow_html=True
    )
    
    st.markdown(
    "<p style='color:white !important; font-size:24px;'>✨ WELCOME ✨</p>",
    unsafe_allow_html=True
    )
    
    st.markdown(
        "<h1 style='color:#facc15 !important;'>🎄 Secret Santa, Sorted 🎄</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='color:white !important; font-size:21px;'>A little magic, wherever your friends are! ✨</p>",
        unsafe_allow_html=True
    )

    st.markdown("### 🎁 ❄️ 🎅")

    st.markdown("</div>", unsafe_allow_html=True)

elif page == "Home":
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
        elif len(pin) < 6:
            st.error("For better security, PIN must contain at least 6 characters.")
        else:
            try:
                code = generate_group_code()
                while get_group(code):
                    code = generate_group_code()

                group_result = supabase.table("santa_groups").insert({
                    "group_code": code,
                    "group_name": group_name.strip(),
                    "organizer_name": organizer.strip(),
                    "organizer_pin_hash": hash_pin(pin),
                    "budget": float(budget),
                    "exchange_date": str(exchange_date)
                }).select().execute()

                if not group_result.data:
                    raise RuntimeError("Group could not be created.")

                group_id = group_result.data[0]["id"]
                supabase.table("participants").insert({
                    "group_id": group_id,
                    "name": organizer.strip(),
                    "pin_hash": hash_pin(pin),
                    "wishlist": wishlist.strip()
                }).execute()

                st.success("Your group has been created!")
                st.code(code)
                st.warning("Save your group code. Share it with your friends!")
            except Exception as e:
                st.error("Could not create the group. Please check the error below.")
                st.exception(e)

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
        group = get_group(code)
        if not group:
            st.error("Group not found. Check the code.")
        elif get_assignments(group["id"]):
            st.error("The Secret Santa draw is already complete.")
        elif not name.strip() or not pin.strip():
            st.error("Please enter your name and PIN.")
        elif len(pin) < 6:
            st.error("PIN must contain at least 6 characters.")
        else:
            people = get_participants(group["id"])
            if any(p["name"].lower() == name.strip().lower() for p in people):
                st.error("This name is already registered.")
            else:
                try:
                    supabase.table("participants").insert({
                        "group_id": group["id"],
                        "name": name.strip(),
                        "pin_hash": hash_pin(pin),
                        "wishlist": wishlist.strip()
                    }).execute()
                    st.success(f"Welcome to the group! 🎉")
                except Exception as e:
                    st.error("Could not create the group. Please check the error below.")
                    st.exception(e)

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
        group = get_group(code)
        if not group:
            st.error("Group not found.")
        else:
            people = get_participants(group["id"])
            person = next(
                (p for p in people if p["name"].lower() == name.strip().lower()),
                None
            )
            if person is None or not verify_pin(pin, person["pin_hash"]):
                st.error("Incorrect name or PIN.")
            else:
                assignments = get_assignments(group["id"])
                match = next(
                    (a for a in assignments if a["giver_id"] == person["id"]),
                    None
                )
                if not match:
                    st.warning("The organizer has not generated the draw yet.")
                else:
                    recipient = next(
                        (p for p in people if p["id"] == match["receiver_id"]),
                        None
                    )
                    if recipient:
                        st.balloons()
                        st.success("Your Secret Santa match is...")
                        st.title(f"🎅 {recipient['name']} 🎁")
                        st.markdown("### 💝 Their wishlist")
                        st.write(recipient.get("wishlist") or "No wishlist added.")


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
        group = get_group(group_code)
        if group and verify_pin(organizer_pin, group["organizer_pin_hash"]):
            st.session_state["organizer_group_code"] = group_code
        else:
            st.error("Incorrect group code or organizer PIN.")

    authorized_code = st.session_state.get("organizer_group_code")
    if authorized_code:
        group = get_group(authorized_code)
        if not group:
            st.session_state.pop("organizer_group_code", None)
            st.error("Group no longer exists.")
        else:
            people = get_participants(group["id"])
            assignments = get_assignments(group["id"])
            st.success(f"Welcome, {group['organizer_name']}! 🎄")
            st.markdown(f"### Group code: {group['group_code']}")

            col1, col2, col3 = st.columns(3)
            col1.metric("Participants", len(people))
            col2.metric("Gift Budget", f"₹{group.get('budget', 0)}")
            col3.metric("Exchange Date", group.get("exchange_date", "Not set"))

            st.markdown("### 👥 Participant List")
            for person in people:
                st.write("🎁", person["name"])

            if not assignments:
                st.warning("The draw has not been completed.")
                if len(people) < 3:
                    st.info("At least 3 participants are required.")
                elif st.button("🎲 Generate Secret Santa Draw"):
                    pairs = make_assignments(people)
                    if not pairs:
                        st.error("Could not generate a valid draw.")
                    else:
                        try:
                            rows = [
                                {
                                    "group_id": group["id"],
                                    "giver_id": giver_id,
                                    "receiver_id": receiver_id
                                }
                                for giver_id, receiver_id in pairs
                            ]
                            supabase.table("assignments").insert(rows).execute()
                            st.balloons()
                            st.success("Secret Santa assignments generated!")
                            st.info("Participants can now reveal their matches.")
                            st.rerun()
                        except Exception:
                            st.error("The draw could not be saved. Please refresh and try again.")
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
