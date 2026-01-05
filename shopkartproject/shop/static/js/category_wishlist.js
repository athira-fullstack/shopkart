// static/js/category_wishlist.js
// Safe: uses event delegation and logs so we can see what's happening.
document.addEventListener("DOMContentLoaded", function () {
  // Clicks anywhere on the page for wishlist buttons (delegation)
  document.body.addEventListener("click", function (e) {
    // find closest wishlist button (works if click hits icon or button)
    const btn = e.target.closest(".wishlist-btn");
    if (!btn) return;

    // Prevent default navigation if inside an <a>
    e.preventDefault();

    // find the <i> inside (if any)
    const icon = btn.querySelector("i") || btn;

    // Debug log (open Browser Console to see this)
    console.log("Wishlist click:", { btn, icon });

    // Toggle classes for color (works with bootstrap text-* utilities)
    icon.classList.toggle("text-danger");
    icon.classList.toggle("text-secondary");

    // Optional: add a small visual feedback for a moment (no scaling)
    btn.classList.add("clicked-temp");
    setTimeout(() => btn.classList.remove("clicked-temp"), 300);
  });
});
