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
        const $aliasPopup = $("#asignarPopupOverlay");
        // Configure this instance without extending or changing the shared popup.
        const $aliasContent = $("#asignarPopupContent");
        const $aliasTitle = $aliasContent.find("h1").first()
            .attr({id: "asignarPopupTitle", tabindex: "-1"});
        $aliasContent.attr({
            role: "dialog", "aria-modal": "true",
            "aria-labelledby": "asignarPopupTitle", "aria-describedby": "dictionary-alias-description",
        }).css("background", "var(--popup-background, white)");
        $("#asignarCheckboxContainer").append(
            document.getElementById("dictionary-alias-content-template").content.cloneNode(true)
        );
        const $aliasForm = $("#asignarForm");
        const $aliasEntries = $("#dictionary-alias-entries");
        const $aliasError = $("#dictionary-alias-error");
        const $aliasStatus = $("#dictionary-alias-status");
        const $aliasSave = $("#asignarButton").val("Guardar asignaciones y continuar");
        const $aliasRetry = $("#dictionary-alias-retry");
        let aliasBusy = false;
        let aliasCanSave = false;
        let aliasOpen = false;
        let inertElements = [];
        let previousOverflow = "";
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
            const blocked = value || aliasOpen;
            $choice.prop("disabled", blocked || !catalogLoaded);
            $load.prop("disabled", blocked);
            $fields.prop("disabled", blocked || !editable);
            $save.prop("disabled", blocked || !editable);
            $form.attr("aria-busy", String(value));
        }

        function request(url, options = {}) {
            return $.ajax({url, dataType: "json", cache: false, timeout: 30000, ...options});
        }

        function requestError(xhr) {
            return xhr.responseJSON?.error || "No se pudo completar la petición. Comprueba tu conexión y tu sesión y vuelve a intentarlo.";
        }

        function openAliasPopup() {
            if (!aliasOpen) {
                aliasOpen = true;
                previousOverflow = document.body.style.overflow;
                document.body.style.overflow = "hidden";
                // Block the background without making the popup's ancestors inert.
                for (let node = $aliasPopup[0]; node && node !== document.body; node = node.parentElement) {
                    for (const sibling of node.parentElement.children) {
                        if (sibling !== node && !sibling.inert) {
                            sibling.inert = true;
                            inertElements.push(sibling);
                        }
                    }
                }
                $aliasPopup.removeClass("hidden").css("display", "flex");
            }
            $aliasTitle.trigger("focus");
        }

        function closeAliasPopup() {
            if (!aliasOpen) return;
            aliasOpen = false;
            $aliasPopup.addClass("hidden").css("display", "none");
            inertElements.forEach(element => { element.inert = false; });
            inertElements = [];
            document.body.style.overflow = previousOverflow;
            setBusy(busy);
            $choice.trigger("focus");
        }

        // The shared popup hides its close button and disables outside-click dismissal.
        // Keep keyboard focus inside it until the assignments have been saved.
        $aliasPopup[0].addEventListener("keydown", function (event) {
            if (!aliasOpen) return;
            if (event.key === "Escape") {
                event.preventDefault();
                event.stopPropagation();
            } else if (event.key === "Tab") {
                const $focusable = $aliasPopup.find("select, input, button, [tabindex]")
                    .filter(":visible:not(:disabled)").filter(function () { return this.tabIndex >= 0; });
                const first = $focusable[0];
                const last = $focusable[$focusable.length - 1];
                if (!first) {
                    event.preventDefault();
                    $aliasTitle.trigger("focus");
                } else if (event.shiftKey && (document.activeElement === first || document.activeElement === $aliasTitle[0])) {
                    event.preventDefault();
                    last.focus();
                } else if (!event.shiftKey && document.activeElement === last) {
                    event.preventDefault();
                    first.focus();
                }
            }
        }, true);
        document.addEventListener("focusin", function (event) {
            if (aliasOpen && !$aliasPopup[0].contains(event.target)) $aliasTitle.trigger("focus");
        });

        function setAliasBusy(value) {
            aliasBusy = value;
            $aliasForm.attr("aria-busy", String(value));
            $aliasEntries.find("select").each(function () {
                $(this).prop("disabled", value || !$(this).data("editable"));
            });
            $aliasSave.prop("disabled", value || !aliasCanSave);
            $aliasRetry.prop("disabled", value);
        }

        function renderPending(items) {
            const previous = new Map();
            $aliasEntries.find("select").each(function () {
                previous.set(JSON.stringify([$(this).data("dictionary"), $(this).data("alias")]), $(this).val());
            });
            const pending = items.filter(item => item.pendientes.length);
            $aliasEntries.empty();
            showError($aliasError);
            $aliasRetry.prop("hidden", true);
            aliasCanSave = pending.length > 0 && pending.every(item => item.puede_editar && item.atributos.length);
            let count = 0;
            pending.forEach(function (item) {
                const $group = $("<section>", {class: "dictionary-alias-group"});
                $group.append($("<h3>", {text: item.modelo}));
                item.pendientes.forEach(function (entry) {
                    const id = `dictionary-alias-${++count}`;
                    const $row = $("<div>", {class: "dictionary-alias-row"});
                    const $label = $("<label>", {for: id, text: entry.alias || "(Encabezado vacío)"});
                    const $select = $("<select>", {id, required: true})
                        .data("dictionary", String(item.id)).data("alias", entry.alias)
                        .data("editable", item.puede_editar && item.atributos.length > 0);
                    $select.append($("<option>", {value: "", text: "Selecciona un atributo…"}));
                    item.atributos.forEach(function (key) {
                        $select.append($("<option>", {value: key, text: key}));
                    });
                    const saved = previous.get(JSON.stringify([String(item.id), entry.alias]));
                    if (saved && item.atributos.includes(saved)) $select.val(saved);
                    $row.append($label, $select);
                    if (entry.archivos.length) {
                        $row.append($("<small>", {text: "Archivos: " + entry.archivos.join(", ")}));
                    }
                    $group.append($row);
                });
                if (!item.puede_editar || !item.atributos.length) {
                    $group.append($("<p>", {class: "dictionary-error", text: !item.puede_editar
                        ? "Necesitas permiso de edición para resolver los alias de este modelo."
                        : "Este diccionario no tiene atributos válidos para asignar."}));
                    $aliasRetry.prop("hidden", false);
                }
                $aliasEntries.append($group);
            });
            $aliasStatus.text(`${count} alias pendientes de asignación.`);
            if (pending.length) {
                openAliasPopup();
            } else {
                closeAliasPopup();
            }
            setAliasBusy(false);
        }

        $aliasRetry.on("click", function () {
            if (!aliasBusy) loadCatalog();
        });
        $aliasForm.on("submit", function (event) {
            event.preventDefault();
            if (aliasBusy || !aliasCanSave || !this.reportValidity()) return;
            const assignments = Object.create(null);
            $aliasEntries.find("select").each(function () {
                const pk = $(this).data("dictionary");
                if (!assignments[pk]) assignments[pk] = Object.create(null);
                assignments[pk][$(this).data("alias")] = $(this).val();
            });
            showError($aliasError);
            setAliasBusy(true);
            $aliasStatus.text("Guardando todas las asignaciones…");
            request($aliasForm.attr("action"), {
                method: "POST", contentType: "application/json; charset=UTF-8", processData: false,
                headers: {"X-CSRFToken": csrfToken}, data: JSON.stringify({asignaciones: assignments}),
            }).done(function () {
                // Check again: another import may have added pending aliases meanwhile.
                loadCatalog();
            }).fail(function (xhr) {
                showError($aliasError, requestError(xhr));
                $aliasStatus.text("No se han confirmado las asignaciones. Elige Actualizar pendientes para comprobar el estado actual.");
                $aliasRetry.prop("hidden", false);
                setAliasBusy(false);
            });
        });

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
            if (aliasOpen) setAliasBusy(true);
            clearErrors($selector);
            $loadStatus.text("Cargando modelos…");
            request($selector.attr("data-catalog-url")).done(function (data) {
                csrfToken = data.csrf_token;
                dictionaries.clear();
                $choice.empty().append($("<option>", {value: "", text: "Selecciona un modelo…"}));
                $.each(data.diccionarios, function (_, item) {
                    dictionaries.set(String(item.id), item);
                    $choice.append($("<option>", {value: String(item.id), text: item.modelo}));
                });
                catalogLoaded = true;
                renderPending(data.diccionarios);
                $loadStatus.text(dictionaries.size ? "Elige un modelo para mostrar su contenido." : "Todavía no hay diccionarios.");
            }).fail(function (xhr) {
                showError($selectorError, requestError(xhr));
                if (aliasOpen) {
                    showError($aliasError, requestError(xhr));
                    $aliasStatus.text("No se pudo comprobar si quedan alias pendientes.");
                    $aliasRetry.prop("hidden", false);
                    setAliasBusy(false);
                }
                $loadStatus.text("Pulsa Cargar para volver a intentarlo.");
            }).always(function () { setBusy(false); });
        }

        function loadSelected() {
            if (busy || aliasOpen) return;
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
            if (busy || aliasOpen || !editable || !selectedId) return;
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
            if (dirty || busy || aliasOpen) {
                event.preventDefault();
                event.originalEvent.returnValue = "";
            }
        });
        loadCatalog();
    });
})(django.jQuery);
