const checkout = document.getElementById("checkout");
const problem = document.getElementById("problem");

checkout.addEventListener("click", async () => {
  checkout.disabled = true;
  problem.hidden = true;
  try {
    const response = await fetch("/cart/checkout", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ product_id: checkout.dataset.product, price: Number(checkout.dataset.price) }),
    });
    const result = await response.json();
    if (response.ok) {
      location.href = checkout.dataset.order;
      return;
    }
    problem.textContent = result.error;
  } catch {
    problem.textContent = "The order wasn't placed. Check your connection and try again.";
  }
  problem.hidden = false;
  checkout.disabled = false;
});
// Coming back with the browser's Back button can restore the disabled state.
addEventListener("pageshow", () => { checkout.disabled = false; });
