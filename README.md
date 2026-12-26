# Challenge 8: Driftwood Audio (price manipulation, easy to medium)

**Organisers only. This file and `solve.py` contain the solution.** The Docker image copies only `app/`.

## Run

    docker build -t driftwood . && docker run --rm -p 8008:8000 driftwood

Or without Docker: `cd app && pip install -r requirements.txt && python3 app.py`. Either way, open http://127.0.0.1:8008.

Set the `FLAG` environment variable to change the flag. Set `SECRET_KEY` if carts should survive a restart.

## Player brief

> Driftwood Audio sells one thing: a pair of walnut headphones for ₹24,999. Every visitor gets ₹500 of store credit, and the shop takes nothing else. Take the headphones home anyway.

## Solution

1. Add the headphones to the cart and click "Checkout with wallet". The wallet is ₹24,499 short.
2. In Burp, open Proxy > HTTP history, find the checkout request and send it to Repeater:

       POST /cart/checkout
       {"product_id":"hp-900","price":24999}

3. Change the price to 500 or less and send it. The JSON response contains the flag:

       {"flag":"NOVA{...}","ok":true,"order":{"name":"Driftwood HP-900","price":499},"wallet":1}

To see it in the browser instead, turn Intercept on, click "Checkout with wallet", edit the price and forward the request. The order page shows the flag.

`POST /cart/add` sends the same two fields and has the same flaw. If you edit it in Repeater, the browser's cart won't change, because the cart is stored in the `session` cookie. Use Intercept for that one.

`python3 solve.py http://127.0.0.1:8008` checks all of this, including that the honest route fails.

## Hints, mildest first

1. The page has nothing to edit. What does your browser send when you click "Checkout with wallet"?
2. The shop already knows what its headphones cost. Why does the request mention a price?
3. Send that request again with a price your wallet can cover, and read the response.

## The flaw and the fix

`read_line` in `app/app.py` checks that `price` is a number, then uses it without comparing it to the catalog. Add-to-cart and checkout both rely on it. The fix is to take only the product ID from the browser and look the price up on the server: `line_price = item["price"]`.

## Notes

- Any price up to ₹500 works, including 0 and negative numbers.
- Each visitor's cart and wallet are kept in a signed cookie, so players can't affect each other. To start over, clear the site's cookies.

## Deploy to Render

Push this folder to a **private** GitHub repository (it contains the flag and the solution). In Render, choose New > Blueprint, connect the repository, and click Deploy Blueprint. `render.yaml` holds the settings.
