(function($) {
    $(document).ready(function() {
        const nameInput = $("#id_name");
        const slugInput = $("#id_slug");

        if (!nameInput.length || !slugInput.length)
            return;

        nameInput.on("keyup change", function() {
            if (slugInput.val() === "") {
                slugInput.val(URLify(nameInput.val(), 255));
            }
        });
    });
})(django.jQuery);
