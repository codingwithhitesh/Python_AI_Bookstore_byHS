from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.core.config import settings
from app.models.entities import User, Book, Order, ChatMessage


def find_book_details(db: Session, book_name: str) -> str:
    # This Python function is exposed to the LLM as a tool.
    book = db.scalar(
        select(Book).where(Book.book_name.ilike(f"%{book_name}%")).limit(1)
    )
    if book is None:
        return f"No book matching '{book_name}' was found."
    return (
        f"Book: {book.book_name}; price: {book.selling_price}; "
        f"available stock: {book.stock_quantity}."
    )


def _get_chat_model():
    if not settings.groq_api_key:
        raise HTTPException(
            status_code=503,
            detail="AI is not configured. Add GROQ_API_KEY to your .env file."
        )
    from langchain_groq import ChatGroq
    return ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=0.2
    )


def chat_with_customer(db: Session, user_id: int, message: str) -> str:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    model = _get_chat_model()

    # Tool calling: the model may request a database lookup.
    from langchain_core.tools import tool
    from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage

    @tool
    def search_books(book_name: str) -> str:
        """Find a book by name and return its current price and stock quantity."""
        return find_book_details(db, book_name)

    tools = [search_books]
    model_with_tools = model.bind_tools(tools)

    # Persisted conversation history: separate conversation for each customer.
    history_rows = list(
        db.scalars(
            select(ChatMessage)
            .where(ChatMessage.user_id == user_id)
            .order_by(ChatMessage.timestamp.desc())
            .limit(12)
        ).all()
    )
    history_rows.reverse()

    history = []
    for row in history_rows:
        if row.sender == "USER":
            history.append(HumanMessage(content=row.content))
        else:
            history.append(AIMessage(content=row.content))

    order_count = len(list(db.scalars(select(Order).where(Order.user_id == user_id)).all()))
    system = SystemMessage(content=f"""
You are a concise, polite customer support assistant for Jaipur Book Store.
Store location: Chaura Rasta, Jaipur.
Customer name: {user.user_name}
Customer status: {user.user_status.value}
Total orders: {order_count}
Whenever asked about book price or availability, use the search_books tool.
Do not guess stock or prices. Keep answers short.
""")
    messages = [system] + history + [HumanMessage(content=message)]
    response = model_with_tools.invoke(messages)

    # Handle one or more tool calls.
    while response.tool_calls:
        messages.append(response)
        for call in response.tool_calls:
            if call["name"] == "search_books":
                result = search_books.invoke(call["args"])
            else:
                result = "Unknown tool."
            messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))
        response = model_with_tools.invoke(messages)

    answer = str(response.content)
    db.add(ChatMessage(user_id=user_id, sender="USER", content=message))
    db.add(ChatMessage(user_id=user_id, sender="ASSISTANT", content=answer))
    db.commit()
    return answer


def general_chat(message: str) -> str:
    model = _get_chat_model()
    prompt = (
        "You are the customer support assistant for Jaipur Book Store. "
        "Working hours: Monday-Friday, 9 AM-4 PM. "
        "Politely decline questions unrelated to the bookstore.\n\n"
        f"Customer question: {message}"
    )
    return str(model.invoke(prompt).content)
