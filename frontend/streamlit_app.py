# FRONT END CODE FOR JAIPUR BOOKSTORE MANAGEMENT CONSOLE

import os
from typing import Any

import requests
import streamlit as st

# ------------------------------------------------------------
# PAGE CONFIGURATION
# ------------------------------------------------------------
st.set_page_config(
    page_title="Jaipur Bookstore | Admin",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_PREFIX = "/Jaipur-BookStore-online/ai"
LOCAL_BASE_URL = "http://127.0.0.1:8000"


def normalize_api_url(raw_url: str) -> str:
    """Normalize a FastAPI base URL so it always includes API_PREFIX once."""
    cleaned = (raw_url or "").strip().rstrip("/")
    if not cleaned:
        cleaned = LOCAL_BASE_URL
    if cleaned.endswith("/docs"):
        cleaned = cleaned[: -len("/docs")].rstrip("/")
    if API_PREFIX in cleaned:
        base, _ = cleaned.split(API_PREFIX, 1)
        return f"{base.rstrip('/')}{API_PREFIX}"
    return f"{cleaned}{API_PREFIX}"


def get_backend_root(api_url: str) -> str:
    normalized = normalize_api_url(api_url)
    return normalized.split(API_PREFIX, 1)[0].rstrip("/")


def is_running_on_render() -> bool:
    return any(
        os.getenv(k)
        for k in ("RENDER", "RENDER_SERVICE_ID", "RENDER_EXTERNAL_URL")
    )


raw_env_api_url = (
    os.getenv("API_URL")
    or os.getenv("BACKEND_API_URL")
    or f"{LOCAL_BASE_URL}{API_PREFIX}"
)
DEFAULT_API_URL = normalize_api_url(raw_env_api_url)

BOOK_CATEGORIES = ["Science", "Finance", "Arts", "Kids", "Novel"]
GENDERS = ["MALE", "FEMALE", "NOT_SPECIFIED"]
USER_STATUSES = ["STUDENT", "PROFESSIONAL", "HOMEMAKER"]

# ------------------------------------------------------------
# CUSTOM STYLING
# ------------------------------------------------------------
st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
      html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
      .stApp { background: #f5f7fb; }
      [data-testid="stHeader"] { background: rgba(245,247,251,0.92); }
      [data-testid="stSidebar"] { background: #111827; }
      [data-testid="stSidebar"] * { color: #e5e7eb !important; }
      [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #cbd5e1 !important; }
      [data-testid="stSidebar"] hr { border-color: #334155; }
      .brand { font-family: 'Manrope', sans-serif; font-size: 1.35rem; font-weight: 800; color: white; letter-spacing: -0.5px; }
      .brand-sub { color: #94a3b8; font-size: 0.78rem; margin-top: -8px; }
      .page-kicker { color: #64748b; font-size: 0.78rem; text-transform: uppercase; letter-spacing: 1.5px; font-weight: 700; }
      .page-title { font-family: 'Manrope', sans-serif; color: #172033; font-size: 2rem; font-weight: 800; letter-spacing: -1px; margin: 0 0 4px 0; }
      .page-subtitle { color: #64748b; margin-bottom: 1.3rem; }
      .metric-card { background: white; border: 1px solid #e7ebf2; border-radius: 15px; padding: 18px 20px; box-shadow: 0 3px 12px rgba(15,23,42,.035); min-height: 118px; }
      .metric-label { color: #64748b; font-size: .82rem; font-weight: 600; }
      .metric-value { color: #172033; font-family: 'Manrope', sans-serif; font-size: 1.8rem; font-weight: 800; margin-top: 8px; }
      .metric-icon { font-size: 1.25rem; float: right; background: #eef2ff; padding: 8px 10px; border-radius: 10px; }
      .section-heading { font-family: 'Manrope', sans-serif; font-size: 1.12rem; font-weight: 800; color: #172033; margin: 12px 0 4px; }
      .section-hint { color: #64748b; font-size: .86rem; margin-bottom: 12px; }
      .info-panel { background: white; border: 1px solid #e7ebf2; border-radius: 14px; padding: 16px 18px; }
      div[data-testid="stForm"] { background: white; border: 1px solid #e7ebf2; border-radius: 14px; padding: 18px; }
      div[data-testid="stDataFrame"] { border: 1px solid #e7ebf2; border-radius: 12px; overflow: hidden; }
      .stButton > button, .stFormSubmitButton > button { border-radius: 9px; font-weight: 700; min-height: 2.55rem; }
      .stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] { border-radius: 9px; }
      .small-note { color: #64748b; font-size: .8rem; }
      [data-testid="stChatMessage"] { border: 1px solid #e7ebf2; border-radius: 13px; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------
# SESSION STATE + API HELPERS
# ------------------------------------------------------------
if "api_url" not in st.session_state:
    st.session_state.api_url = DEFAULT_API_URL
if "general_chat" not in st.session_state:
    st.session_state.general_chat = []
if "customer_chat" not in st.session_state:
    st.session_state.customer_chat = []
if "active_cart" not in st.session_state:
    st.session_state.active_cart = None


def safe_index(options: list[str], value: Any, default: int = 0) -> int:
    try:
        return options.index(value)
    except ValueError:
        return default


def api_call(method: str, endpoint: str, **kwargs: Any):
    """Call the FastAPI backend and show useful error messages."""
    base_url = normalize_api_url(st.session_state.api_url)
    url = f"{base_url}/{endpoint.lstrip('/')}"
    try:
        response = requests.request(method, url, timeout=90, **kwargs)
        if not response.ok:
            try:
                detail = response.json()
            except ValueError:
                detail = response.text
            st.error(f"API returned {response.status_code}: {detail}")
            return None
        if response.status_code == 204 or not response.content:
            return {"success": True}
        return response.json()
    except requests.exceptions.ConnectionError:
        if "127.0.0.1" in url or "localhost" in url:
            st.error(
                f"Cannot connect to FastAPI at `{url}`. On Render, set the `API_URL` "
                "environment variable to your deployed FastAPI service URL."
            )
        else:
            st.error(
                f"Cannot connect to FastAPI at `{url}`. Confirm the backend Render service "
                "is live (free instances can take ~50s to wake from spin-down)."
            )
    except requests.exceptions.Timeout:
        st.error("The API request timed out. Backend cold starts or AI requests can take longer; try again.")
    except requests.exceptions.RequestException as exc:
        st.error(f"Request failed: {exc}")
    except ValueError:
        st.error("The API response was not valid JSON.")
    return None


def page_header(kicker: str, title: str, subtitle: str):
    st.markdown(f'<div class="page-kicker">{kicker}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="page-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="page-subtitle">{subtitle}</div>', unsafe_allow_html=True)


def metric_card(label: str, value: Any, icon: str):
    st.markdown(
        f'<div class="metric-card"><span class="metric-icon">{icon}</span>'
        f'<div class="metric-label">{label}</div><div class="metric-value">{value}</div></div>',
        unsafe_allow_html=True,
    )


def show_table(data, empty_message: str):
    if data is None:
        return
    if not data:
        st.info(empty_message)
        return
    st.dataframe(data, use_container_width=True, hide_index=True)


# ------------------------------------------------------------
# SIDEBAR NAVIGATION
# ------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="brand">📚 Jaipur Bookstore</div>', unsafe_allow_html=True)
    st.markdown('<div class="brand-sub">MANAGEMENT CONSOLE</div>', unsafe_allow_html=True)
    st.markdown("---")
    selected_page = st.radio(
        "WORKSPACE",
        ["Overview", "Books", "Customers", "Cart & Orders", "AI Assistant", "RAG Documents"],
        label_visibility="visible",
        format_func=lambda x: {
            "Overview": "▦   Overview",
            "Books": "▤   Book inventory",
            "Customers": "♙   Customers",
            "Cart & Orders": "🛒   Cart & orders",
            "AI Assistant": "✧   AI assistant",
            "RAG Documents": "▧   RAG documents",
        }[x],
    )
    st.markdown("---")
    st.caption("BACKEND CONNECTION")
    entered_url = st.text_input(
        "FastAPI base URL",
        value=st.session_state.api_url,
        help="Backend root or full URL ending in /Jaipur-BookStore-online/ai.",
        label_visibility="collapsed",
    )
    st.session_state.api_url = normalize_api_url(entered_url)

    if is_running_on_render() and ("127.0.0.1" in st.session_state.api_url or "localhost" in st.session_state.api_url):
        st.warning("Set `API_URL` in Render Environment to your FastAPI service URL.")

    if st.button("Check backend", use_container_width=True):
        root_url = get_backend_root(st.session_state.api_url)
        try:
            r = requests.get(f"{root_url}/", timeout=15)
            if r.status_code < 500:
                st.success(f"FastAPI is reachable ({r.status_code})")
            else:
                st.warning(f"Backend responded with {r.status_code}")
        except requests.RequestException:
            st.error("Backend is not reachable")
    st.markdown("---")
    st.markdown('<div class="small-note">Python · FastAPI · SQLAlchemy · Groq</div>', unsafe_allow_html=True)

# ------------------------------------------------------------
# OVERVIEW
# ------------------------------------------------------------
if selected_page == "Overview":
    page_header("WORKSPACE / OVERVIEW", "Good day, bookstore team 👋", "A quick look at your bookstore operations.")
    books = api_call("GET", "/books/", params={"page": 1, "size": 100})
    users = api_call("GET", "/users/", params={"page": 1, "size": 100})
    book_count = len(books) if isinstance(books, list) else "—"
    user_count = len(users) if isinstance(users, list) else "—"
    stock_count = sum(int(b.get("stock_quantity", 0)) for b in books) if isinstance(books, list) else "—"
    inventory_value = sum(int(b.get("selling_price", 0)) * int(b.get("stock_quantity", 0)) for b in books) if isinstance(books, list) else None

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("BOOK TITLES", book_count, "📚")
    with c2:
        metric_card("REGISTERED CUSTOMERS", user_count, "👥")
    with c3:
        metric_card("UNITS IN STOCK", stock_count, "▣")
    with c4:
        metric_card("INVENTORY VALUE", f"₹{inventory_value:,}" if inventory_value is not None else "—", "₹")

    st.markdown('<div class="section-heading">Recently listed books</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-hint">Your current inventory from the FastAPI service.</div>', unsafe_allow_html=True)
    if isinstance(books, list) and books:
        show_table(books[:8], "No books have been added yet.")
    elif books == []:
        st.info("Your inventory is empty. Open Book inventory to add your first title.")
    st.caption("Counts reflect the first 100 records returned by the current paginated API.")

# ------------------------------------------------------------
# BOOK INVENTORY
# ------------------------------------------------------------
elif selected_page == "Books":
    page_header("CATALOGUE", "Book inventory", "Add, review, update and remove titles in your catalogue.")
    tab_view, tab_add, tab_edit, tab_delete = st.tabs(["All books", "＋ Add a book", "Edit a book", "Delete a book"])

    with tab_view:
        books = api_call("GET", "/books/", params={"page": 1, "size": 100})
        if isinstance(books, list):
            search = st.text_input("Search this list", placeholder="Search by title, author or category...")
            filtered = [b for b in books if search.lower() in " ".join(str(v) for v in b.values()).lower()] if search else books
            st.caption(f"Showing {len(filtered)} of {len(books)} returned books")
            show_table(filtered, "No books match your search." if search else "No books found. Add your first book.")

    with tab_add:
        st.markdown('<div class="section-heading">Add a new title</div>', unsafe_allow_html=True)
        with st.form("create_book_form", clear_on_submit=True):
            a, b = st.columns(2)
            with a:
                book_name = st.text_input("Book title")
                writer_name = st.text_input("Author / writer")
                category = st.selectbox("Category", BOOK_CATEGORIES)
            with b:
                selling_price = st.number_input("Selling price (₹)", min_value=0, step=1)
                stock_quantity = st.number_input("Opening stock", min_value=0, step=1)
            submitted = st.form_submit_button("Add book to inventory", type="primary", use_container_width=True)
            if submitted:
                payload = {
                    "book_name": book_name.strip(),
                    "writer_name": writer_name.strip(),
                    "selling_price": int(selling_price),
                    "stock_quantity": int(stock_quantity),
                    "category": category,
                }
                if len(payload["book_name"]) < 3 or len(payload["writer_name"]) < 3:
                    st.warning("Book title and writer name must contain at least 3 characters.")
                else:
                    result = api_call("POST", "/books/", json=payload)
                    if result:
                        st.success(f"Added '{payload['book_name']}' successfully.")
                        st.json(result)

    with tab_edit:
        books = api_call("GET", "/books/", params={"page": 1, "size": 100})
        if isinstance(books, list) and books:
            book_options = {f"{b['book_name']} (ID: {b['book_id']})": b for b in books}
            chosen_label = st.selectbox("Choose a book", list(book_options))
            chosen = book_options[chosen_label]
            with st.form("edit_book_form"):
                a, b = st.columns(2)
                with a:
                    edit_name = st.text_input("Book title", value=chosen["book_name"])
                    edit_writer = st.text_input("Author / writer", value=chosen["writer_name"])
                    edit_category = st.selectbox(
                        "Category",
                        BOOK_CATEGORIES,
                        index=safe_index(BOOK_CATEGORIES, chosen.get("category")),
                    )
                with b:
                    edit_price = st.number_input("Selling price (₹)", min_value=0, step=1, value=int(chosen["selling_price"]))
                    edit_stock = st.number_input("Stock quantity", min_value=0, step=1, value=int(chosen["stock_quantity"]))
                if st.form_submit_button("Save changes", type="primary", use_container_width=True):
                    payload = {
                        "book_name": edit_name.strip(),
                        "writer_name": edit_writer.strip(),
                        "selling_price": int(edit_price),
                        "stock_quantity": int(edit_stock),
                        "category": edit_category,
                    }
                    result = api_call("PUT", f"/books/{chosen['book_id']}", json=payload)
                    if result:
                        st.success("Book updated successfully.")
                        st.json(result)
        else:
            st.info("Add a book first to use the edit option.")

    with tab_delete:
        books = api_call("GET", "/books/", params={"page": 1, "size": 100})
        if isinstance(books, list) and books:
            delete_options = {f"{b['book_name']} (ID: {b['book_id']})": b for b in books}
            delete_label = st.selectbox("Select a title to delete", list(delete_options), key="delete_book_choice")
            target = delete_options[delete_label]
            st.warning(f"You are about to delete **{target['book_name']}**. This action cannot be undone.")
            confirm = st.checkbox("I understand; delete this book", key="confirm_delete_book")
            if st.button("Delete selected book", type="primary", disabled=not confirm):
                result = api_call("DELETE", f"/books/{target['book_id']}")
                if result:
                    st.success(result.get("message", "Book deleted."))
                    st.rerun()
        else:
            st.info("There are no books to delete.")

# ------------------------------------------------------------
# CUSTOMERS
# ------------------------------------------------------------
elif selected_page == "Customers":
    page_header("PEOPLE", "Customer management", "View registered customers and add new bookstore users.")
    tab_view, tab_add, tab_edit, tab_delete = st.tabs(["Customer list", "＋ Add customer", "Edit customer", "Delete customer"])
    with tab_view:
        users = api_call("GET", "/users/", params={"page": 1, "size": 100})
        if isinstance(users, list):
            show_table(users, "No customers registered yet.")
    with tab_add:
        with st.form("create_user_form", clear_on_submit=True):
            user_name = st.text_input("Customer name")
            a, b = st.columns(2)
            with a:
                gender = st.selectbox("Gender", GENDERS, index=2)
            with b:
                user_status = st.selectbox("Customer type", USER_STATUSES)
            if st.form_submit_button("Create customer", type="primary", use_container_width=True):
                if len(user_name.strip()) < 3:
                    st.warning("Customer name must contain at least 3 characters.")
                else:
                    result = api_call(
                        "POST",
                        "/users/",
                        json={"user_name": user_name.strip(), "gender": gender, "user_status": user_status},
                    )
                    if result:
                        st.success("Customer created successfully.")
                        st.json(result)
    with tab_edit:
        users = api_call("GET", "/users/", params={"page": 1, "size": 100})
        if isinstance(users, list) and users:
            options = {f"{u['user_name']} (ID: {u['user_id']})": u for u in users}
            label = st.selectbox("Choose customer", list(options), key="edit_customer_select")
            u = options[label]
            with st.form("edit_user_form"):
                name = st.text_input("Customer name", value=u["user_name"])
                a, b = st.columns(2)
                with a:
                    gender = st.selectbox("Gender", GENDERS, index=safe_index(GENDERS, u.get("gender"), default=2))
                with b:
                    status = st.selectbox("Customer type", USER_STATUSES, index=safe_index(USER_STATUSES, u.get("user_status")))
                if st.form_submit_button("Save customer", type="primary", use_container_width=True):
                    result = api_call(
                        "PUT",
                        f"/users/{u['user_id']}",
                        json={"user_name": name.strip(), "gender": gender, "user_status": status},
                    )
                    if result:
                        st.success("Customer updated.")
                        st.json(result)
        else:
            st.info("Add a customer first to use the edit option.")
    with tab_delete:
        users = api_call("GET", "/users/", params={"page": 1, "size": 100})
        if isinstance(users, list) and users:
            options = {f"{u['user_name']} (ID: {u['user_id']})": u for u in users}
            label = st.selectbox("Choose customer to delete", list(options), key="delete_customer_select")
            u = options[label]
            confirm = st.checkbox(f"Confirm deletion of {u['user_name']}", key="confirm_delete_user")
            if st.button("Delete customer", type="primary", disabled=not confirm):
                result = api_call("DELETE", f"/users/{u['user_id']}")
                if result:
                    st.success(result.get("message", "Customer deleted."))
                    st.rerun()
        else:
            st.info("No customers to delete.")

# ------------------------------------------------------------
# CART & ORDERS
# ------------------------------------------------------------
elif selected_page == "Cart & Orders":
    page_header("SALES", "Cart & orders", "Add titles to a customer's cart and convert the cart into an order.")
    tab_cart, tab_order = st.tabs(["Build a cart", "Place an order"])
    with tab_cart:
        users = api_call("GET", "/users/", params={"page": 1, "size": 100})
        books = api_call("GET", "/books/", params={"page": 1, "size": 100})
        if isinstance(users, list) and users and isinstance(books, list) and books:
            user_options = {f"{u['user_name']} (ID: {u['user_id']})": u for u in users}
            book_options = {f"{b['book_name']} · ₹{b['selling_price']} · stock {b['stock_quantity']} (ID: {b['book_id']})": b for b in books}
            with st.form("add_cart_item_form"):
                selected_user = st.selectbox("Customer", list(user_options))
                selected_book = st.selectbox("Book", list(book_options))
                quantity = st.number_input("Quantity", min_value=1, step=1, value=1)
                submitted = st.form_submit_button("Add to customer's cart", type="primary", use_container_width=True)
                if submitted:
                    user = user_options[selected_user]
                    book = book_options[selected_book]
                    if int(quantity) > int(book["stock_quantity"]):
                        st.warning("Requested quantity is greater than the available stock.")
                    else:
                        result = api_call(
                            "POST",
                            "/store/cart/items",
                            json={"user_id": user["user_id"], "book_id": book["book_id"], "quantity": int(quantity)},
                        )
                        if result:
                            st.session_state.active_cart = result
                            st.success("Book added to cart.")
                            st.json(result)
        else:
            st.info("You need at least one customer and one book before creating a cart.")
        if st.session_state.active_cart:
            st.markdown("#### Most recently updated cart")
            st.json(st.session_state.active_cart)
    with tab_order:
        st.markdown("Place an order using the cart ID returned when you add a book to a customer's cart.")
        current_cart_id = st.session_state.active_cart.get("cart_id") if st.session_state.active_cart else None
        cart_id = st.number_input("Cart ID", min_value=1, step=1, value=int(current_cart_id or 1))
        st.warning("Placing an order clears the cart and reduces book stock. Check the cart ID before proceeding.")
        confirm_order = st.checkbox("I have checked the cart and want to place this order.")
        if st.button("Place order", type="primary", disabled=not confirm_order):
            result = api_call("POST", f"/store/orders/{int(cart_id)}")
            if result:
                st.success("Order placed successfully!")
                st.json(result)
                if st.session_state.active_cart and st.session_state.active_cart.get("cart_id") == int(cart_id):
                    st.session_state.active_cart = None

# ------------------------------------------------------------
# GENERAL + CUSTOMER AI CHAT
# ------------------------------------------------------------
elif selected_page == "AI Assistant":
    page_header("ARTIFICIAL INTELLIGENCE", "Bookstore AI assistant", "Ask general questions or start a customer-aware conversation.")
    chat_tab, customer_tab = st.tabs(["General assistant", "Customer assistant"])

    def render_chat(history, key_prefix, customer_id=None):
        for item in history:
            with st.chat_message(item["role"]):
                st.markdown(item["content"])
        prompt = st.chat_input("Message the bookstore assistant...", key=f"{key_prefix}_input")
        if prompt:
            history.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    if customer_id is None:
                        response = api_call("GET", "/GeneralChat", params={"msg": prompt})
                    else:
                        response = api_call("GET", f"/customer/{int(customer_id)}/askAi", params={"msg": prompt})
                    if response and "answer" in response:
                        answer = str(response["answer"])
                        st.markdown(answer)
                        history.append({"role": "assistant", "content": answer})

    with chat_tab:
        render_chat(st.session_state.general_chat, "general")
        if st.button("Clear general conversation"):
            st.session_state.general_chat = []
            st.rerun()
    with customer_tab:
        customer_id = st.number_input("Customer ID", min_value=1, step=1, key="ai_customer_id")
        render_chat(st.session_state.customer_chat, "customer", customer_id=int(customer_id))
        if st.button("Clear customer conversation"):
            st.session_state.customer_chat = []
            st.rerun()

# ------------------------------------------------------------
# RAG DOCUMENT ASSISTANT
# ------------------------------------------------------------
elif selected_page == "RAG Documents":
    page_header("KNOWLEDGE BASE", "RAG document assistant", "Ask questions grounded in PDF documents stored in your backend docs folder.")
    st.markdown(
        '<div class="info-panel"><b>How this works</b><br><span class="small-note">Place your PDF files in the project docs/ folder. The backend reads those PDFs, creates embeddings using your configured LLM/embedding provider, and stores vectors in Chroma.</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown(" ")
    left, right = st.columns([1, 2])
    with left:
        st.markdown("#### 1. Index documents")
        st.caption("Run this after adding or changing PDFs in docs/.")
        if st.button("Ingest PDF documents", type="primary", use_container_width=True):
            with st.spinner("Reading PDFs and creating embeddings..."):
                result = api_call("POST", "/rag/ingest")
            if result:
                st.success(result.get("message", "Ingestion completed."))
                st.metric("Chunks added", result.get("chunks_added", 0))
    with right:
        st.markdown("#### 2. Ask your documents")
        question = st.text_area("Your question", placeholder="Example: What is the bookstore's return policy?", height=110)
        if st.button("Ask document assistant", use_container_width=True):
            if not question.strip():
                st.warning("Enter a question first.")
            else:
                with st.spinner("Searching documents and generating an answer..."):
                    result = api_call("POST", "/rag/ask", json={"question": question.strip()})
                if result and "answer" in result:
                    st.markdown("#### Answer")
                    st.markdown(result["answer"])

st.markdown("---")
st.caption("Jaipur Bookstore · Streamlit frontend connected to your FastAPI backend")
