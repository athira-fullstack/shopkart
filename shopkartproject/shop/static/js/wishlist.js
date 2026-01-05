document.addEventListener("DOMContentLoaded", function () {
    const removeButtons = document.querySelectorAll(".remove-wishlist");

    removeButtons.forEach((button) => {
        button.addEventListener("click", function () {
            const productId = this.dataset.productId;

            fetch("/remove-from-wishlist/", {
                method: "POST",
                headers: {
                    "X-CSRFToken": getCookie("csrftoken"),
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({ product_id: productId }),
            })
                .then((response) => {
                    if (!response.ok) throw new Error("Network response was not ok");
                    return response.json();
                })
                .then((data) => {
                    if (data.success) {
                        // Remove the product card smoothly
                        const card = this.closest(".wishlist-card");
                        card.style.transition = "all 0.3s ease";
                        card.style.opacity = "0";
                        card.style.transform = "translateY(-10px)";
                        setTimeout(() => card.remove(), 300);

                        // Update item count in the heading
                        const countElement = document.querySelector(".fw-bold span");
                        if (countElement) {
                            const newCount = parseInt(countElement.textContent) - 1;
                            countElement.textContent = `(${newCount} items)`;
                        }

                        // If wishlist is empty after removing
                        if (document.querySelectorAll(".wishlist-card").length === 1) {
                            setTimeout(() => {
                                location.reload();
                            }, 400);
                        }
                    } else {
                        alert("Failed to remove the product from your wishlist.");
                    }
                })
                .catch((error) => {
                    console.error("Error removing wishlist item:", error);
                });
        });
    });

    // Function to get CSRF token (required for Django POST)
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
