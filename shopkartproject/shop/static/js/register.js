document.addEventListener("DOMContentLoaded", function () {
    const form = document.getElementById("registerForm");
    const passwordInput = document.getElementById("password");
    const passwordAlert = document.getElementById("passwordAlert");

    form.addEventListener("submit", function (e) {
        const password = passwordInput.value.trim();
        if (password.length < 6) {
            e.preventDefault();
            passwordAlert.classList.remove("d-none");
            passwordInput.focus();
        } else {
            passwordAlert.classList.add("d-none");
            // form submits naturally
        }
    });
});
