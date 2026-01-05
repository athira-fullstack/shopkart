// login.js

document.addEventListener("DOMContentLoaded", function() {
    const loginForm = document.getElementById("loginForm");
    const contactInput = document.getElementById("contact");
    const contactError = document.getElementById("contactError");
    const clearBtn = document.querySelector(".clear-btn");

    // Show clear button when typing
    contactInput.addEventListener("input", function() {
        if (contactInput.value.length > 0) {
            clearBtn.classList.remove("d-none");
            contactInput.classList.remove("is-invalid");
            contactError.classList.add("d-none");
        } else {
            clearBtn.classList.add("d-none");
        }
    });

    // Clear input on clicking X
    clearBtn.addEventListener("click", function() {
        contactInput.value = "";
        clearBtn.classList.add("d-none");
        contactInput.focus();
    });

    // Form submit validation
    loginForm.addEventListener("submit", function(e) {
        let valid = true;
        const contact = contactInput.value.trim();

        // Empty check
        if (!contact) {
            contactInput.classList.add("is-invalid");
            contactError.querySelector(".error-text").textContent = "Enter your email or mobile number";
            contactError.classList.remove("d-none");
            valid = false;
        }
        // Mobile number check
        else if (/^\d+$/.test(contact)) {
            if (contact.length < 10) {
                contactInput.classList.add("is-invalid");
                contactError.querySelector(".error-text").textContent = "Enter a valid mobile number";
                contactError.classList.remove("d-none");
                valid = false;
            }
        }
        // Email check
        else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(contact)) {
            contactInput.classList.add("is-invalid");
            contactError.querySelector(".error-text").textContent = "Enter a valid email address";
            contactError.classList.remove("d-none");
            valid = false;
        }

        if (!valid) {
            e.preventDefault(); // Stop form submission if invalid
        }
    });
});
