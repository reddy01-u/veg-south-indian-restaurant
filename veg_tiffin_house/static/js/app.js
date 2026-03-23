document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[data-qty-stepper]").forEach((stepper) => {
        const input = stepper.querySelector("input");
        const min = Number(input?.min ?? 0);
        const max = Number(input?.max ?? 99);

        stepper.querySelectorAll("[data-step]").forEach((button) => {
            button.addEventListener("click", () => {
                if (!input) {
                    return;
                }

                const delta = Number(button.getAttribute("data-step") || 0);
                const current = Number(input.value || 0);
                const nextValue = Math.min(max, Math.max(min, current + delta));
                input.value = nextValue;
            });
        });
    });

    document.querySelectorAll("[data-confirm]").forEach((button) => {
        button.addEventListener("click", (event) => {
            const message = button.getAttribute("data-confirm") || "Are you sure?";
            if (!window.confirm(message)) {
                event.preventDefault();
            }
        });
    });

    window.setTimeout(() => {
        document.querySelectorAll(".flash").forEach((flash) => {
            flash.classList.add("flash-hidden");
        });
    }, 3500);
});
