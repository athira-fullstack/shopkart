document.addEventListener("DOMContentLoaded", function () {
  const wishlistBtn = document.getElementById("wishlistBtn");

  if (wishlistBtn) {
    wishlistBtn.addEventListener("click", function () {
      const productId = this.dataset.productId;
      const icon = this.querySelector("i");

      fetch("/toggle-wishlist/", {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
          "X-CSRFToken": getCookie("csrftoken"),
        },
        body: `product_id=${productId}`,
      })
        .then((response) => response.json())
        .then((data) => {
          if (data.status === "added") {
            wishlistBtn.classList.add("active");
            icon.classList.remove("bi-heart");
            icon.classList.add("bi-heart-fill");
            icon.classList.add("text-danger");
          } else if (data.status === "removed") {
            wishlistBtn.classList.remove("active");
            icon.classList.remove("bi-heart-fill", "text-danger");
            icon.classList.add("bi-heart", "text-secondary");
          } else if (data.error) {
            console.error("Error:", data.error);
          }
        })
        .catch((error) => console.error("Wishlist toggle failed:", error));
    });
  }

  function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== "") {
      const cookies = document.cookie.split(";");
      for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i].trim();
        if (cookie.substring(0, name.length + 1) === name + "=") {
          cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
          break;
        }
      }
    }
    return cookieValue;
  }
});
