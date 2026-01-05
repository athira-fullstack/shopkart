document.addEventListener("DOMContentLoaded", function () {
    const proceedBtn = document.querySelector(".proceed-btn");
    const signInBtn = document.querySelector(".sign-in-btn");

    if (proceedBtn) {
        proceedBtn.addEventListener("click", function () {
            console.log("Proceed to signup clicked!");
        });
    }

    if (signInBtn) {
        signInBtn.addEventListener("click", function () {
            console.log("Sign in clicked!");
        });
    }
});
