from sqlalchemy import select, func
from sqlalchemy.orm import Session
from fastapi import HTTPException

from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage,
    ToolMessage
)

from app.core.config import settings
from app.models.entities import User, Book, Order, ChatMessage


# 1. FIND BOOK DETAILS

def find_book_details(db: Session, book_name: str) -> str:

    book = db.scalar(
        select(Book)
        .where(Book.book_name.ilike(f"%{book_name}%"))
        .limit(1)
    )

    if book is None:
        return f"No book matching '{book_name}' was found."

    return (
        f"Book: {book.book_name}, "
        f"Price: {book.selling_price}, "
        f"Stock: {book.stock_quantity}"
    )


# 2. CREATE AI MODEL

def _get_chat_model():

    if not settings.groq_api_key:
        raise HTTPException(
            status_code=503,
            detail="AI is not configured. Add GROQ_API_KEY to your .env file."
        )

    return ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=0.2
    )


# 3. CHAT WITH CUSTOMER

def chat_with_customer(db: Session, user_id: int, message: str) -> str:

    # Find user
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    model = _get_chat_model()

    # Create book search tool
    @tool
    def search_books(book_name: str) -> str:
        """Find a book and return its price and stock."""
        return find_book_details(db, book_name)

    model_with_tools = model.bind_tools([search_books])

    # Get previous conversations
    old_chats = db.scalars(
        select(ChatMessage)
        .where(ChatMessage.user_id == user_id)
        .order_by(ChatMessage.timestamp.desc())
        .limit(12)
    ).all()

    # Count customer orders
    order_count = db.scalar(
        select(func.count())
        .select_from(Order)
        .where(Order.user_id == user_id)
    )

    # System instructions
    messages = [
        SystemMessage(content=f"""
You are a polite customer support assistant for Jaipur Book Store.
Store location: Chaura Rasta, Jaipur.
Customer name: {user.user_name}
Customer status: {user.user_status.value}
Total orders: {order_count}
Use search_books whenever asked about book prices or availability.
Never guess prices or stock.
Keep answers short.
""")
    ]

    # Add previous messages
    for chat in reversed(old_chats):

        if chat.sender == "USER":
            messages.append(HumanMessage(content=chat.content))
        else:
            messages.append(AIMessage(content=chat.content))

    # Add current customer message
    messages.append(HumanMessage(content=message))

    # Ask AI
    response = model_with_tools.invoke(messages)

    # Handle tool calls
    while response.tool_calls:

        messages.append(response)

        for call in response.tool_calls:

            if call["name"] == "search_books":
                result = search_books.invoke(call["args"])
            else:
                result = "Unknown tool."

            messages.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=call["id"]
                )
            )

        response = model_with_tools.invoke(messages)

    # Get final answer
    answer = str(response.content)

    # Save customer message
    db.add(ChatMessage(
        user_id=user_id,
        sender="USER",
        content=message
    ))

    # Save AI response
    db.add(ChatMessage(
        user_id=user_id,
        sender="ASSISTANT",
        content=answer
    ))

    db.commit()

    return answer


# 4. GENERAL CHAT

def general_chat(message: str) -> str:

    model = _get_chat_model()

    prompt = f"""
You are the customer support assistant for Jaipur Book Store.
Working hours: Monday-Friday, 9 AM-6 PM.
Politely decline questions unrelated to the bookstore.

Customer question: {message}
"""

    response = model.invoke(prompt)

    return str(response.content)
