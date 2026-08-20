document.addEventListener("DOMContentLoaded", () => {
    const order_fields = document.querySelectorAll("#existing-image-forms .order-field input")
    let max = 0;
    order_fields.forEach(field => {
        if (field.valueAsNumber > max) {
            max = field.valueAsNumber;
        }
    });
    order_fields[order_fields.length - 1].value = max + 1;
});
