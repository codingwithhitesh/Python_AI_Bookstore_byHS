# Jaipur Book Store — Python/FastAPI Reference Project

This is a **learning translation/reference implementation** based on the Java Spring Boot
Bookstore source you uploaded. It is intended to help you read and understand the Python
equivalents before rebuilding the project yourself.

## Included features

- User create/list/get/update/delete
- Book create/list/get/update/delete and name search
- SQLAlchemy relationships for User, Book, Cart, CartItem and Order
- Add books to cart and place an order
- Pagination using `page` and `size` query parameters
- Pydantic request/response validation
- General AI chat using Groq
- Customer-specific AI chat with database-backed message history
- LLM tool calling to look up current book price and stock
- PDF RAG ingestion and question answering using Chroma + Ollama embeddings

## Important differences from the Java source

1. The Java project uses in-memory H2. This Python learning version uses SQLite by default
   so data survives application restarts. Change `DATABASE_URL` to PostgreSQL when ready.
2. The active Java AI service uses Spring AI `InMemoryChatMemory`. This Python version stores
   customer chat messages in the `chat_messages` table, so its memory persists across restarts.
3. The Java RAG project uses `SimpleVectorStore` and a custom embedding configuration. This
   Python version uses Chroma with Ollama embeddings. It is a functional equivalent, not the
   same implementation.
4. The Java source has no authentication/JWT implementation, so this reference does not invent
   a login/security layer.
5. Order processing follows your Java cart/order concept, but this version also checks and
   decreases book stock at checkout and clears cart items. This is an intentional improvement.
6. This is a learning baseline, not production-ready commerce software. Before deployment,
   add authentication/authorization, payment handling, transaction/concurrency controls,
   stricter CORS, migrations, tests, and robust order-item snapshots.

## 1. Create virtual environment (Windows PowerShell)

```powershell
py -3.12 -m venv venv
.env\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.env\Scripts\Activate.ps1
```

## 2. Configure environment

```powershell
copy .env.example .env
```

Add your own Groq API key to `.env`:
```env
GROQ_API_KEY=your_real_key_here
```
Never commit `.env` or publish your API key.

## 3. Run

```powershell
uvicorn main:app --reload
```

Open:
- API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/

The database file `bookstore.db` is created automatically on first startup.

## 4. Example API calls

### Create a user
`POST /Jaipur-BookStore-online/ai/users/`

```json
{
  "user_name": "Rahul",
  "gender": "MALE",
  "user_status": "STUDENT"
}
```

### Create a book
`POST /Jaipur-BookStore-online/ai/books/`

```json
{
  "book_name": "Python Basics",
  "writer_name": "A Sharma",
  "selling_price": 450,
  "stock_quantity": 10,
  "category": "Science"
}
```

### List books with pagination
`GET /Jaipur-BookStore-online/ai/books/?page=1&size=5`

### Search books
`GET /Jaipur-BookStore-online/ai/books/search?name=python`

### Add to cart
`POST /Jaipur-BookStore-online/ai/store/cart/items`

```json
{
  "user_id": 1,
  "book_id": 1,
  "quantity": 2
}
```

### Place order
`POST /Jaipur-BookStore-online/ai/store/orders/1`

## 5. AI chat

The normal CRUD API works without an AI key. AI endpoints require a valid `GROQ_API_KEY`.

- General chat: `GET /Jaipur-BookStore-online/ai/GeneralChat?msg=What%20are%20your%20working%20hours`
- Customer chat: `GET /Jaipur-BookStore-online/ai/customer/1/askAi?msg=What%20books%20do%20you%20have`

The customer assistant can call the `search_books` tool for current price and stock data.
Customer conversation messages are saved in SQLite.

## 6. PDF RAG

1. Install/start Ollama.
2. Download the embedding model:

```powershell
ollama pull nomic-embed-text
```

3. Put policy PDFs inside `docs/`.
4. Call `POST /Jaipur-BookStore-online/ai/rag/ingest`.
5. Ask a question using `POST /Jaipur-BookStore-online/ai/rag/ask`:

```json
{
  "question": "What is the return policy?"
}
```

RAG requires Groq for answer generation and Ollama for embeddings.

## Suggested reading order

1. `main.py`
2. `app/core/database.py`
3. `app/models/entities.py`
4. `app/schemas/book.py` and `app/schemas/user.py`
5. `app/services/book_service.py`
6. `app/routers/books.py`
7. Repeat the same pattern for users
8. `app/services/cart_order_service.py`
9. `app/routers/cart_orders.py`
10. `app/services/ai_service.py`
11. `app/services/rag_service.py`

## Key Spring-to-Python mapping

| Spring Boot | This project |
|---|---|
| `@SpringBootApplication` | `FastAPI(...)` in `main.py` |
| `@RestController` | `APIRouter` |
| `@GetMapping`, `@PostMapping` | `@router.get`, `@router.post` |
| JPA Entity | SQLAlchemy model |
| Spring Data Repository | SQLAlchemy query in service |
| DTO | Pydantic schema |
| `@Autowired` / constructor DI | `Depends()` for request dependencies |
| `application.properties` | `.env` + `core/config.py` |
| Spring AI ChatClient | LangChain chat model |
| Spring AI `@Tool` | `@tool` function |
| Spring AI VectorStore | Chroma vector store |
