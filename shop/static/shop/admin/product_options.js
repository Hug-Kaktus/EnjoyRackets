document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll(".product-option-group") .forEach(group => {
        const search = group.querySelector(".product-option-search");

        if (!search)
            return;

        const chips = group.querySelectorAll(".option-chip");

        search.addEventListener("input", () => {
            const query = search.value.trim().toLowerCase();
            chips.forEach(chip => {
            const match = chip.dataset.name.includes(query);

            chip.classList.toggle("option-chip-hidden", !match);
            });
        });
    });
});
