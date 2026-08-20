(function($) {
    $(function() {
        const nameInput = $("#id_name");
        const slugInput = $("#id_slug");

        const originalSlug = slugInput.val();

        const params = new URLSearchParams(window.location.search);
        const isEnglish = params.get("language") === "en" || params.get("language") === null;

        nameInput.on("input", function() {
            if (isEnglish) {
                slugInput.val(URLify(nameInput.val(), 255));
            }
        });
    });
})(django.jQuery);
