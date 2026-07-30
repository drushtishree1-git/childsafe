document.addEventListener("DOMContentLoaded", () => {
    const btn = document.getElementById("btn-open-dashboard");
    if (btn) {
        btn.addEventListener("click", () => {
            window.open("http://127.0.0.1:8000/", "_blank");
        });
    }
});
