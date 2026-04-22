// ------------------------------
// HAMBURGER MENU TOGGLE
// ------------------------------
document.addEventListener("DOMContentLoaded", () => {
    const toggle = document.getElementById("nav-toggle");
    const menu = document.getElementById("navMenu");

    if (toggle && menu) {
        toggle.addEventListener("click", () => {
            toggle.classList.toggle("active");
            menu.classList.toggle("open");

            const expanded = toggle.getAttribute("aria-expanded") === "true";
            toggle.setAttribute("aria-expanded", String(!expanded));
        });

        // Close menu when clicking outside
        document.addEventListener("click", (e) => {
            if (!menu.contains(e.target) && !toggle.contains(e.target)) {
                menu.classList.remove("open");
                toggle.classList.remove("active");
                toggle.setAttribute("aria-expanded", "false");
            }
        });

        // ESC key closes menu
        document.addEventListener("keydown", (e) => {
            if (e.key === "Escape") {
                menu.classList.remove("open");
                toggle.classList.remove("active");
                toggle.setAttribute("aria-expanded", "false");
            }
        });
    }

    // ------------------------------
    // CLEAR CHAT BUTTON HANDLER
    // ------------------------------
    const clearBtn = document.getElementById("clearChatBtn");

    if (clearBtn) {
        clearBtn.addEventListener("click", async (event) => {
            event.preventDefault();

            if (!confirm("Are you sure you want to clear your chat history?")) {
                return;
            }

            // Get CSRF token
            const csrftoken = document.cookie
                .split("; ")
                .find(row => row.startsWith("csrftoken="))
                ?.split("=")[1];

            // Send delete request
            const response = await fetch("/chatbot/clear/", {
                method: "POST",
                headers: {
                    "X-CSRFToken": csrftoken,
                    "Content-Type": "application/json"
                }
            });

            const data = await response.json();

            if (data.status === "ok") {
                alert("Chat history cleared!");

                // Clear messages in UI if chat-box exists
                const box = document.getElementById("chat-box");
                if (box) {
                    box.innerHTML = "";
                }
            }
        });
    }
});
