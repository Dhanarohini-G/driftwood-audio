const add = document.getElementById("add");
const problem = document.getElementById("problem");

add.addEventListener("click", async () => {
  const id = add.dataset.product;
  add.disabled = true;
  problem.hidden = true;
  try {
    const response = await fetch("/cart/add", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ product_id: id, price: window.catalog[id] }),
    });
    if (!response.ok) throw new Error();
    location.href = add.dataset.cart;
  } catch {
    problem.textContent = "The headphones weren't added. Check your connection and try again.";
    problem.hidden = false;
    add.disabled = false;
  }
});
// Coming back with the browser's Back button can restore the disabled state.
addEventListener("pageshow", () => { add.disabled = false; });
