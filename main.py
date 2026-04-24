from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import sqlite3
import re
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

app = FastAPI(title="Shopkeeper Chat API")
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")


# ─────────────────────────── DATABASE ───────────────────────────

def get_product(product_name: str):
    conn = sqlite3.connect("stock.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT name, stock, price FROM products WHERE LOWER(name) LIKE ?",
        (f"%{product_name.lower()}%",)
    )
    result = cursor.fetchone()
    conn.close()
    return result


def get_all_products():
    conn = sqlite3.connect("stock.db")
    cursor = conn.cursor()
    cursor.execute("SELECT name, stock, price FROM products ORDER BY name")
    results = cursor.fetchall()
    conn.close()
    return results


# ─────────────────────────── NLP HELPERS ───────────────────────────

# Keywords for intent detection
STOCK_INFO_KEYWORDS   = ["price", "rate", "cost", "stock", "available", "kitna", "info", "detail", "how much"]
AVAILABILITY_KEYWORDS = ["units", "pcs", "pieces", "items", "quantity", "do you have", "got", "hai", "chahiye", "khahiye"]
NON_ACTIONABLE_KEYWORDS = ["later", "update soon", "check later", "will see", "baad mein", "thik hai", "ok", "okay", "noted"]

def detect_intent(message: str) -> str:
    msg = message.lower()

    # 1. Non-actionable check (first priority)
    if any(kw in msg for kw in NON_ACTIONABLE_KEYWORDS):
        # If ONLY non-actionable words, classify as non_actionable
        has_product = extract_product_name(message) is not None
        has_qty     = extract_quantity(message) is not None
        if not has_product and not has_qty:
            return "non_actionable"

    # 2. Stock info / price request
    if any(kw in msg for kw in STOCK_INFO_KEYWORDS):
        return "check_stock"

    # 3. Availability / quantity check
    if extract_quantity(message) or any(kw in msg for kw in AVAILABILITY_KEYWORDS):
        return "check_availability"

    return "unknown"


def extract_product_name(message: str):
    """Try each word and multi-word combo against DB."""
    msg_lower = message.lower()
    words = msg_lower.split()

    # Try 2-word combinations first (e.g., "soft drink", "water bottle", "floor cleaner")
    for i in range(len(words) - 1):
        combo = f"{words[i]} {words[i+1]}"
        result = get_product(combo)
        if result:
            return combo

    # Then single words
    for word in words:
        clean = re.sub(r"[^a-z]", "", word)
        if len(clean) >= 3:
            result = get_product(clean)
            if result:
                return clean

    return None


def extract_quantity(message: str):
    match = re.search(r"\b(\d+)\b", message)
    return int(match.group()) if match else None


# ─────────────────────────── LLM FALLBACK ───────────────────────────

def ask_llm(message: str, context: str = ""):
    system_prompt = (
        "You are a friendly Indian shopkeeper assistant. "
        "Answer naturally and briefly in 1-2 sentences. "
        "Use simple English. If asked about products not in context, say you don't carry them."
    )
    if context:
        system_prompt += f"\n\nStore inventory context:\n{context}"

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": message}
        ],
        max_tokens=150
    )
    return response.choices[0].message.content.strip()


# ─────────────────────────── REQUEST MODEL ───────────────────────────

class ChatRequest(BaseModel):
    message: str


# ─────────────────────────── ROUTES ───────────────────────────

@app.get("/")
def ui(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/products")
def list_products():
    """Return all products — used to populate the sidebar."""
    products = get_all_products()
    return [{"name": p[0], "stock": p[1], "price": p[2]} for p in products]


@app.post("/chat")
def chat(req: ChatRequest):
    user_msg = req.message.strip()
    if not user_msg:
        return {"reply": "Please type a message.", "intent": "empty", "product": None}

    intent   = detect_intent(user_msg)
    product  = extract_product_name(user_msg)
    quantity = extract_quantity(user_msg)

    # ── Non-actionable ──
    if intent == "non_actionable":
        return {
            "reply": "Got it! Come back when you need something. 🙂",
            "intent": "non_actionable",
            "product": None
        }

    # ── Product found in DB ──
    if product:
        data = get_product(product)
        if data:
            name, stock, price = data

            # Availability check with quantity
            if intent == "check_availability" and quantity:
                if stock >= quantity:
                    total = quantity * price
                    return {
                        "reply": f"✅ Yes! We have {stock} units of **{name.title()}** in stock. "
                                 f"{quantity} pcs will cost ₹{total:,} (₹{price}/unit).",
                        "intent": intent,
                        "product": {"name": name, "stock": stock, "price": price}
                    }
                else:
                    return {
                        "reply": f"❌ Sorry, only {stock} units of **{name.title()}** available. "
                                 f"You asked for {quantity}.",
                        "intent": intent,
                        "product": {"name": name, "stock": stock, "price": price}
                    }

            # Stock + price info (default for check_stock)
            return {
                "reply": f"📦 **{name.title()}** — Price: ₹{price}/unit | Stock: {stock} units available.",
                "intent": intent,
                "product": {"name": name, "stock": stock, "price": price}
            }

        return {
            "reply": f"Sorry, '{product}' is not in our inventory.",
            "intent": intent,
            "product": None
        }

    # ── No product detected → LLM fallback ──
    # Give LLM a small context snapshot of top products
    all_products = get_all_products()
    context_lines = [f"{p[0].title()}: ₹{p[2]}/unit, {p[1]} in stock" for p in all_products[:15]]
    context = "\n".join(context_lines)

    reply = ask_llm(user_msg, context)
    return {
        "reply": reply,
        "intent": "llm_fallback",
        "product": None
    }