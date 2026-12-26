"""Driftwood Audio: a deliberately vulnerable shop (client-trusted price).

Every visitor has ₹500 of store credit and the only product costs ₹24,999. The page
never shows an editable price, but the add-to-cart and checkout requests both carry one
and the server believes it.
"""
import json
import os
import secrets

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

FLAG = os.environ.get("FLAG") or "NOVA{th3_pr1c3_t4g_w4s_ju5t_4_sugg3st10n}"
WALLET = 500  # rupees given to every visitor
PRICE_LIMIT = 10_000_000  # keeps silly numbers out of the session cookie
CATALOG = {"hp-900": {"id": "hp-900", "name": "Driftwood HP-900", "price": 24999}}

app = Flask(__name__)
# The cart lives in Flask's signed cookie: players can read it but not edit it, so the
# price in the requests is the only way in. A random key means a restart empties carts.
app.json.ensure_ascii = False  # show ₹ rather than \u20b9 in responses
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
    SESSION_COOKIE_SAMESITE="Lax",
    MAX_CONTENT_LENGTH=4096,
)


@app.template_filter("rupees")
def rupees(amount):
    """24999 -> ₹24,999, with Indian digit grouping."""
    sign = "−" if amount < 0 else ""
    whole, paise = f"{abs(amount):.2f}".split(".")
    head, tail = whole[:-3], whole[-3:]
    groups = []
    while head:
        groups.insert(0, head[-2:])
        head = head[:-2]
    return sign + "₹" + ",".join(groups + [tail]) + ("" if paise == "00" else "." + paise)


@app.context_processor
def shop_state():
    return {"wallet": session.get("wallet", WALLET), "cart": session.get("cart"),
            "order": session.get("order")}


@app.after_request
def headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    if request.endpoint != "static":
        response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/")
def product():
    return render_template("product.html", product=CATALOG["hp-900"])


def read_line():
    """Read {"product_id", "price"} from the request. Returns (cart line, error response)."""
    body = request.get_json(force=True, silent=True)
    if not isinstance(body, dict):
        return None, (jsonify(error="Send a JSON object."), 400)
    item = CATALOG.get(str(body.get("product_id")))
    if item is None:
        return None, (jsonify(error="We don't sell that product."), 404)
    price = body.get("price")
    # `not (abs(...) <= ...)` also turns away NaN and Infinity.
    if isinstance(price, bool) or not isinstance(price, (int, float)) or not abs(price) <= PRICE_LIMIT:
        return None, (jsonify(error="price must be a number."), 400)

    # THE BUG: the line keeps the price the browser sent. The type is checked but the
    # value is never compared with the catalog. Both add-to-cart and checkout use this.
    # The fix is to ignore the submitted price: line_price = item["price"]
    line_price = round(price, 2)
    return {"product_id": item["id"], "name": item["name"], "price": line_price}, None


@app.post("/cart/add")
def cart_add():
    line, error = read_line()
    if error:
        return error
    session["cart"] = line
    return jsonify(ok=True, cart=line)


@app.get("/cart")
def cart():
    return render_template("cart.html")


@app.post("/cart/remove")
def cart_remove():
    session.pop("cart", None)
    return redirect(url_for("cart"), 303)


@app.post("/cart/checkout")
def checkout():
    if "cart" not in session:
        return jsonify(error="Your cart is empty."), 400
    line, error = read_line()
    if error:
        return error
    balance = session.get("wallet", WALLET)
    if line["price"] > balance:
        short_by = rupees(line["price"] - balance)
        return jsonify(error=f"Your wallet is {short_by} short of this total. We only take "
                             "store credit, so the order wasn't placed."), 402
    session["wallet"] = round(balance - line["price"], 2)
    session["order"] = {"name": line["name"], "price": line["price"]}
    session.pop("cart")
    # The flag is here as well as on /order, so Burp Repeater shows it without the new cookie.
    return jsonify(ok=True, order=session["order"], wallet=session["wallet"], flag=FLAG)


@app.get("/order")
def order():
    if "order" not in session:
        return redirect(url_for("cart"))
    return render_template("order.html", flag=FLAG)


@app.get("/status")
def status():
    return jsonify(service="driftwood-audio", status="ok")


@app.errorhandler(404)
def not_found(_):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 8008)))
