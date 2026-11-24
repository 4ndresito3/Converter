let pagina = 1;
let url;
let limite = 100;
let modelos_filtrar;
let modelos_calcular;
$(document).ready(function (){
    // Obtenemos los modelos del backend
    extraerVariablesInyectadas();
    // Rellenamos el popup de filtrar
    const contenedorFiltrar = $("#filtrarCheckboxContainer");
    incluirModelos(contenedorFiltrar, "filtrar", obtenerModoTipo);
});

function normalizarNombre(nombre){
    return nombre.replace(/_/g, " ").replace(/ny/, "ñ").replace(/^./, nombre[0].toUpperCase())
}
/// ------ Funciones de carga de pagina ------ ///
function extraerVariablesInyectadas(){
    modelos_filtrar = JSON.parse(document.getElementById("modelos").textContent);
    modelos_calcular = JSON.parse(document.getElementById("modelos").textContent);
    console.log(modelos_filtrar);
    url = $("#data-extraction-div").data("url");
}

// Elimina del estado de calcular lo que ya no está seleccionado en filtrar
function sincronizarCalcular() {
    $.each(modelos_calcular, function (nombreModelo, modelo) {
        $.each(modelo.atributos, function (nombreAtributo, atributo) {
            if (modelos_filtrar[nombreModelo].atributos[nombreAtributo].filtrar === false) {
                atributo.filtrar = false;
                atributo.modo = "";
                atributo.valor = "";
            }
        });
        modelo.filtrar = Object.values(modelo.atributos).some(a => a.filtrar);
    });
}

function incluirModelos(contenedor, estado, obtenerOperaciones, esCalcular = false) {
    contenedor.empty();
    if (esCalcular) sincronizarCalcular();

    $.each(modelos_filtrar, function (nombreModelo, modeloFiltrar) {
        // En calcular solo entran los modelos elegidos en filtrar
        if (esCalcular && modeloFiltrar.filtrar === false) return true;
        // En calcular se trabaja sobre su propia copia del estado
        const datosModelo = esCalcular ? modelos_calcular[nombreModelo] : modeloFiltrar;

        const divCompleto = $("<div>", {css: {paddingTop: "10px", paddingBottom: "10px", borderBottom: "1px solid gainsboro"}});
        const divModelo = $("<div>", {css: {display: "flex", alignItems: "center", width: "100%"}});
        const divCheckear = $("<div>", {css: {display: "flex", alignItems: "center"}});
        const divAtributos = $("<div>", {id: `div_${estado}_${nombreModelo}`});

        // $() es un conjunto jQuery vacío: append/prop sobre él no hacen nada
        const idCheckbox = `chk_${estado}_${nombreModelo}`;
        const checkbox = esCalcular ? $() : $("<input>", {type: "checkbox", id: idCheckbox, value: nombreModelo});
        const label = $("<label>", {
            text: normalizarNombre(nombreModelo),
            css: {marginLeft: esCalcular ? '0' : '5px', fontWeight: 'bold', cursor: 'pointer', flexGrow: 1}
        });
        if (!esCalcular) label.attr("for", idCheckbox);

        const flechaDesplegable = $('<span>', {text: '▼', css: {cursor: 'pointer', padding: '0 10px', userSelect: 'none'}});
        const divDesplegar = $("<div>", {css: {flexGrow: 1, display: "flex", justifyContent: "flex-end", alignItems: "center", cursor: "pointer", height: "100%", padding: "5px 0"}});

        divCheckear.append(checkbox, label);
        divDesplegar.append(flechaDesplegable);
        divModelo.append(divCheckear, divDesplegar);

        $.each(datosModelo.atributos, function (nombreAtributo, propiedades) {
            if (esCalcular && modeloFiltrar.atributos[nombreAtributo].filtrar === false) return true;

            const divAtrib = $("<div>", {css: {display: "flex", alignItems: "center", marginLeft: "20px", paddingTop: "5px", paddingBottom: "5px", borderBottom: "1px solid gainsboro"}});
            const divOpcionesFiltro = $("<div>", {
                id: `operaciones_${estado}_${nombreModelo}_${nombreAtributo}`,
                css: {display: "flex", alignItems: "center"}
            });

            const inputValor = $("<input>", {
                type: "text",
                id: `val_${estado}_${nombreModelo}_${nombreAtributo}`,
                placeholder: "Inserte un valor",
                css: {width: "100px"},
                class: "filtro-select",
                change: function () { propiedades.valor = $(this).val(); }
            });

            const selectModo = $("<select>", {
                id: `modo_${estado}_${nombreModelo}_${nombreAtributo}`,
                css: {marginRight: "5px"},
                class: "filtro-select",
                change: function () {
                    const modo = $(this).val();
                    propiedades.modo = modo;
                    inputValor.toggle(modo !== "" && ((!esCalcular && modo !== "Todo") || (esCalcular && modo === "Percentil")));

                    if (esCalcular) {
                        // El select decide si el atributo entra en el cálculo
                        propiedades.filtrar = modo !== "";
                        if (!propiedades.filtrar) { inputValor.val(""); propiedades.valor = ""; }
                        datosModelo.filtrar = Object.values(datosModelo.atributos).some(a => a.filtrar);
                    }
                }
            }).append(
                $('<option>', {value: "", text: "Seleccione una opcion", disabled: true, selected: true, hidden: true})
            );
            obtenerOperaciones(propiedades.tipo).forEach(modo => {
                selectModo.append($('<option>').val(modo).text(modo));
            });

            // Restaurar lo ya elegido (al reabrir el popup)
            if (propiedades.modo) selectModo.val(propiedades.modo);
            inputValor.val(propiedades.valor ?? "");
            inputValor.toggle(!!propiedades.modo && propiedades.modo !== "Todo");

            divOpcionesFiltro.append(selectModo, inputValor);

            // Checkbox de atributo: solo existe en filtrar
            const idCheckboxAtributo = `chk_${estado}_${nombreModelo}_${nombreAtributo}`;
            const checkboxAtrib = esCalcular ? $() : $("<input>", {
                type: "checkbox",
                id: idCheckboxAtributo,
                value: nombreAtributo,
                change: function () {
                    if (this.checked) {
                        checkbox.prop("checked", true);
                        if (!["id", "identificador"].includes($(this).val().toLowerCase()))
                            divOpcionesFiltro.show();
                    } else {
                        divOpcionesFiltro.hide();
                        inputValor.val("");
                        if (divAtributos.find('input[type="checkbox"]:checked').length === 0)
                            checkbox.prop('checked', false);
                    }
                    datosModelo.filtrar = checkbox.prop('checked');
                    propiedades.filtrar = this.checked;
                }
            });

            const labelAtrib = $("<label>", {
                text: normalizarNombre(nombreAtributo),
                css: {marginLeft: esCalcular ? '0' : '5px', fontWeight: 'bold', cursor: esCalcular ? 'default' : 'pointer', flexGrow: 1}
            });
            if (!esCalcular) labelAtrib.attr("for", idCheckboxAtributo);

            // En calcular las opciones se ven siempre; en filtrar, al marcar el checkbox
            if (!esCalcular) divOpcionesFiltro.hide();

            divAtrib.append(checkboxAtrib, labelAtrib, divOpcionesFiltro);
            divAtributos.append(divAtrib);
        });

        divCompleto.append(divModelo, divAtributos);
        contenedor.append(divCompleto);

        // En calcular toda la cabecera despliega; en filtrar solo la flecha (el resto es el checkbox)
        (esCalcular ? divModelo : divDesplegar).on('click', function () {
            divAtributos.slideToggle('fast', function () {
                flechaDesplegable.text(divAtributos.is(':visible') ? '▲' : '▼');
            });
        });
        divAtributos.hide();
    });
}

function renderizarTablas(resultados) {
    const contenedor = $("#contenedor-tablas");
    contenedor.empty();

    let hayResultados = false;

    $.each(resultados, function(nombreModelo, propiedades) {
        const filas = propiedades.datos;
        const pag = propiedades.paginacion;

        if (!filas || filas.length === 0) return;
        hayResultados = true;

        const bloqueModelo = $("<div>", {
            class: "flex flex-col gap-2 min-w-0 max-w-full",
            css: { flex: "1 1 450px" }
        });

        const tituloLegible = nombreModelo.replace(/([a-z])([A-Z])/g, '$1 $2');
        const cabeceraBloque = $("<div>", { class: "flex items-center justify-between" }).append(
            $("<h2>", {
                text: tituloLegible,
                class: "font-semibold text-base text-font-important-light dark:text-font-important-dark"
            }),
            $("<span>", {
                text: `${filas.length} de ${pag.total} filas · Pág. ${pag.pagina}/${pag.total_paginas}`,
                class: "text-xs text-font-subtle-light dark:text-font-subtle-dark"
            })
        );

        const wrapperTabla = $("<div>", {
            class: "border border-base-200 overflow-x-auto rounded-default shadow-xs dark:border-base-800"
        });

        const tabla = $("<table>", {
            class: "result-list block border-base-200 border-spacing-none border-separate w-full lg:table"
        });

        // 1. Cabeceras dinámicas
        const columnas = Object.keys(filas[0]);
        const trHead = $("<tr>");
        columnas.forEach(col => {
            trHead.append(
                $("<th>", {
                    text: normalizarNombre(col),
                    class: "align-middle font-semibold py-2 px-3 text-left text-font-important-light dark:text-font-important-dark whitespace-nowrap border-b border-base-200 dark:border-base-800"
                })
            );
        });

        // 2. Filas de datos
        const tbody = $("<tbody>", { class: "block relative lg:table-row-group" });
        filas.forEach((fila, index) => {
            const tr = $("<tr>", {
                class: "data-row block border border-base-200 mb-3 relative rounded-default lg:table-row lg:border-none lg:mb-0 lg:rounded-none dark:border-base-800"
            });
            if (index % 2 === 0) tr.addClass("bg-base-50 dark:bg-white/[.02]");
            columnas.forEach(col => {
                const valor = (fila[col] !== null && fila[col] !== undefined) ? fila[col] : "-";
                tr.append(
                    $("<td>", {
                        text: valor,
                        class: "align-middle py-2 px-3 border-b border-base-200 dark:border-base-800 whitespace-nowrap"
                    })
                );
            });

            tbody.append(tr);
        });

        tabla.append($("<thead>").append(trHead), tbody);
        wrapperTabla.append(tabla);
        bloqueModelo.append(cabeceraBloque, wrapperTabla);
        contenedor.append(bloqueModelo);
    });

    if (!hayResultados) {
        contenedor.append(
            $("<p>", {
                text: "No se encontraron resultados con los filtros seleccionados.",
                class: "text-center py-8 text-font-subtle-light dark:text-font-subtle-dark"
            })
        );
    }
}

function peticionFiltrarDatos() {
    const payload = {
        filtrar: modelos_filtrar,
        calcular: "",
        pagina: pagina,
        limite: limite,
    };
    function success(response) {
        console.log(response);
        renderizarTablas(response.resultados);
        const hayModelos = Object.keys(response.resultados || {}).length > 0;
        $("#liButtonComparar").toggleClass("hidden", !hayModelos);
        closeMenu();
    }
    pedirDatosBackend(url, payload, success);
}

function peticionCalcularDatos() {
    const payload = {
        filtrar: modelos_filtrar,
        calcular: modelos_calcular,
        pagina: 1,
        limite: limite,
    };
    function success(response) {
        console.log(response);
        renderizarTablas(response.resultados);
        $("#calcularPopupOverlay").addClass("hidden").hide();
        closeMenu();
    }
    pedirDatosBackend(url, payload, success);
}

$(document).off("submit", "#calcularForm").on("submit", "#calcularForm", function (e) {
    e.preventDefault();
    peticionCalcularDatos();
});

/// ------- Eventos y funciones de popups ------- ///
$(document).off("submit", "#filtrarForm").on("submit", "#filtrarForm", function (e) {
    e.preventDefault();
    peticionFiltrarDatos();
});
