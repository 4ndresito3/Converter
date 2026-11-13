(function ($) {
    "use strict";

    $(function () {
        const $selector = $("#dictionary-selector");
        if (!$selector.length) return;
        const $choice = $("#dictionary-choice");
        const $load = $("#dictionary-load");
        const $form = $("#dictionary-form");
        const $fields = $("#dictionary-fields");
        const $entries = $("#dictionary-entries");
        const $save = $("#dictionary-save");
        const $selectorError = $("#dictionary-selector-error");
        const $saveError = $("#dictionary-save-error");
        const $loadStatus = $("#dictionary-status");
        const $saveStatus = $("#dictionary-save-status");
        const dictionaries = new Map();
        const cards = new Map();
        let csrfToken = "";
        let selectedId = "";
        let editable = false;
        let dirty = false;
        let busy = false;
        let catalogLoaded = false;
        let valueId = 0;

        function showError($target, message = "") {
            $target.text(message).prop("hidden", !message);
        }

        function clearErrors($scope) {
            $scope.find(".dictionary-error").text("").prop("hidden", true);
            $scope.find('[aria-invalid="true"]').removeAttr("aria-invalid");
        }

        function changed($card) {
            dirty = true;
            showError($card.find(".dictionary-card-error"));
            showError($saveError);
            $saveStatus.text("");
        }

        function setBusy(value) {
            busy = value;
            $choice.prop("disabled", value || !catalogLoaded);
            $load.prop("disabled", value);
            $fields.prop("disabled", value || !editable);
            $save.prop("disabled", value || !editable);
            $form.attr("aria-busy", String(value));
        }

        function request(url, options = {}) {
            return $.ajax({url, dataType: "json", cache: false, timeout: 30000, ...options});
        }

        function requestError(xhr) {
            return xhr.responseJSON?.error || "No se pudo completar la petición. Comprueba tu conexión y tu sesión y vuelve a intentarlo.";
        }

        function addValue($card, value = "", existing = false) {
            const key = $card.data("key");
            const id = `dictionary-value-error-${++valueId}`;
            const $wrapper = $("<div>", {class: "dictionary-value-wrap"});
            const $row = $("<div>", {class: "dictionary-value"});
            const $input = $("<input>", {
                type: "text", class: "dictionary-value-input", placeholder: "Escribe un valor…",
                "aria-label": `Valor de ${key}`, "aria-describedby": id,
            }).val(value).data("original", existing ? value : null);
            $row.append($input);
            if (editable) {
                $row.append($("<button>", {
                    type: "button", class: "dictionary-remove", text: "×",
                    title: "Quitar valor", "aria-label": `Quitar valor de ${key}`,
                }));
            }
            $wrapper.append($row, $("<p>", {
                id, class: "dictionary-error dictionary-value-error", role: "alert", hidden: true,
            }));
            $card.find(".dictionary-values").append($wrapper);
            return $input;
        }

        function render(data) {
            clearErrors($form);
            $entries.empty();
            cards.clear();
            const compatible = data.campos !== null && !Array.isArray(data.campos) && typeof data.campos === "object" &&
                Object.values(data.campos).every(values => Array.isArray(values) && values.every(value => typeof value === "string"));
            editable = data.puede_editar && compatible;
            $("#dictionary-title").text(data.modelo);
            $("#dictionary-readonly").prop("hidden", data.puede_editar);
            $save.prop("hidden", !editable);
            $form.prop("hidden", false);
            if (!compatible) {
                showError($("#dictionary-content-error"), "El diccionario no tiene un formato compatible con este editor.");
                return;
            }
            $.each(data.campos, function (key, values) {
                const $card = $("<section>", {class: "dictionary-entry", "aria-label": `Clave: ${key}`}).data("key", key);
                $card.append(
                    $("<div>", {class: "dictionary-entry-header"}).append($("<h3>", {class: "dictionary-key", text: key})),
                    $("<p>", {class: "dictionary-error dictionary-card-error", role: "alert", hidden: true}),
                    $("<div>", {class: "dictionary-values"}),
                );
                $.each(values, function (_, value) { addValue($card, value, true); });
                if (editable) {
                    $card.append($("<button>", {
                        type: "button", class: "dictionary-add-value", text: "+",
                        title: "Añadir valor", "aria-label": `Añadir valor a ${key}`,
                    }));
                }
                cards.set(key, $card);
                $entries.append($card);
            });
        }

        function loadCatalog() {
            setBusy(true);
            clearErrors($selector);
            $loadStatus.text("Cargando modelos…");
            request("/api/diccionarios/").done(function (data) {
                csrfToken = data.csrf_token;
                dictionaries.clear();
                $choice.empty().append($("<option>", {value: "", text: "Selecciona un modelo…"}));
                $.each(data.diccionarios, function (_, item) {
                    dictionaries.set(String(item.id), item);
                    $choice.append($("<option>", {value: String(item.id), text: item.modelo}));
                });
                catalogLoaded = true;
                $loadStatus.text(dictionaries.size ? "Elige un modelo para mostrar su contenido." : "Todavía no hay diccionarios.");
            }).fail(function (xhr) {
                showError($selectorError, requestError(xhr));
                $loadStatus.text("Pulsa Cargar para volver a intentarlo.");
            }).always(function () { setBusy(false); });
        }

        function loadSelected() {
            if (busy) return;
            clearErrors($selector);
            if (!catalogLoaded) return loadCatalog();
            const nextId = $choice.val();
            if (dirty && !window.confirm("Hay cambios sin guardar. ¿Quieres descartarlos y cargar el modelo seleccionado?")) {
                $choice.val(selectedId);
                return;
            }
            if (!nextId) {
                selectedId = "";
                dirty = false;
                $form.prop("hidden", true);
                clearErrors($form);
                $loadStatus.text("Elige un modelo para mostrar su contenido.");
                return;
            }
            setBusy(true);
            $loadStatus.text("Cargando diccionario…");
            request(dictionaries.get(nextId).url).done(function (data) {
                render(data);
                selectedId = nextId;
                dirty = false;
                $loadStatus.text("");
                $saveStatus.text("");
            }).fail(function (xhr) {
                $choice.val(selectedId).attr("aria-invalid", "true");
                showError($selectorError, requestError(xhr));
                $loadStatus.text("Se conserva el contenido anterior.");
            }).always(function () { setBusy(false); });
        }

        function serialize() {
            const data = Object.create(null);
            let valid = true;
            cards.forEach(function ($card, key) {
                const values = [];
                $card.find(".dictionary-value-input").each(function () {
                    const $input = $(this);
                    const value = $input.val();
                    if (!value.trim() && value !== $input.data("original")) {
                        showError($input.closest(".dictionary-value-wrap").find(".dictionary-value-error"), "Escribe un valor o elimina este campo.");
                        $input.attr("aria-invalid", "true");
                        valid = false;
                    }
                    values.push(value);
                });
                data[key] = values;
            });
            return valid ? JSON.stringify(data) : null;
        }

        function showSaveErrors(xhr) {
            const errors = xhr.responseJSON?.errors;
            if (!Array.isArray(errors)) {
                showError($saveError, requestError(xhr));
                return;
            }
            const general = [];
            $.each(errors, function (_, error) {
                const $card = cards.get(error.key);
                if (!$card) {
                    general.push(error.message);
                } else if (Number.isInteger(error.index) && $card.find(".dictionary-value-wrap").eq(error.index).length) {
                    const $row = $card.find(".dictionary-value-wrap").eq(error.index);
                    showError($row.find(".dictionary-value-error"), error.message);
                    $row.find("input").attr("aria-invalid", "true");
                } else {
                    showError($card.find(".dictionary-card-error"), error.message);
                }
            });
            if (general.length) showError($saveError, general.join(" "));
        }

        $selector.on("submit", function (event) { event.preventDefault(); loadSelected(); });
        $choice.on("change", loadSelected);
        $entries.on("click", ".dictionary-add-value", function () {
            if (!editable || busy) return;
            const $card = $(this).closest(".dictionary-entry");
            changed($card);
            addValue($card).trigger("focus");
        });
        $entries.on("click", ".dictionary-remove", function () {
            if (!editable || busy) return;
            const $card = $(this).closest(".dictionary-entry");
            $(this).closest(".dictionary-value-wrap").remove();
            changed($card);
        });
        $entries.on("input", ".dictionary-value-input", function () {
            clearErrors($(this).closest(".dictionary-value-wrap"));
            changed($(this).closest(".dictionary-entry"));
        });
        $form.on("submit", function (event) {
            event.preventDefault();
            if (busy || !editable || !selectedId) return;
            clearErrors($form);
            $saveStatus.text("");
            const body = serialize();
            if (body === null) {
                $form.find('[aria-invalid="true"]').first().trigger("focus");
                return;
            }
            setBusy(true);
            $saveStatus.text("Guardando…");
            request(dictionaries.get(selectedId).url, {
                method: "PUT", contentType: "application/json; charset=UTF-8", processData: false,
                headers: {"X-CSRFToken": csrfToken}, data: body,
            }).done(function (data) {
                render(data);
                dirty = false;
                $saveStatus.text("Diccionario guardado correctamente.");
            }).fail(function (xhr) {
                $saveStatus.text("");
                showSaveErrors(xhr);
            }).always(function () {
                setBusy(false);
                $form.find('[aria-invalid="true"]').first().trigger("focus");
            });
        });
        $(window).on("beforeunload", function (event) {
            if (dirty || busy) {
                event.preventDefault();
                event.originalEvent.returnValue = "";
            }
        });
        loadCatalog();
    });
})(django.jQuery);
