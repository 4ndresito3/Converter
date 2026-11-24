let ultimaConsulta = null;   // snapshot de filtros/cálculos de lo que hay en pantalla
let url;
let limite = 100;
let plantilla_modelos;       // catálogo original del backend (nunca se modifica)
let modelos_filtrar = {};    // instancias: { "Pedido": {...}, "Pedido_2": {...} }
let modelos_calcular = {};   // mismas claves que modelos_filtrar
const contadores = {};       // último número usado por modelo (no se reutilizan)

let modeloActual;

$(function () {
    const resultados = document.getElementById("contenedor-tablas");
    modeloActual = resultados.dataset.modelo;
    url = document.getElementById("filtrarForm").action;
    plantilla_modelos = JSON.parse(document.getElementById("modelos").textContent);
    modelos_filtrar = clonar(plantilla_modelos);
    if (modeloActual) {
        const campos = modelos_filtrar[modeloActual].atributos;
        restaurarCampos(campos, `filtros_${modeloActual}`);
        if (campos.provincia?.opciones) normalizarSeleccionProvincias(campos.provincia);
        sincronizarCalcular();
        restaurarCampos(modelos_calcular[modeloActual].atributos, `calcular_${modeloActual}`);
    }

    $("#paginacion-original a").filter(function () {
        return ["...", "…"].includes(this.textContent.trim());
    }).replaceWith(botonBuscarPagina);

    $("#buttonModelos, #buttonComparar").on("click", function (event) {
        event.preventDefault();
        const calcular = this.id === "buttonComparar";
        const estado = calcular ? "calcular" : "filtrar";
        incluirModelos($(`#${estado}CheckboxContainer`), estado,
            calcular ? obtenerCalculoTipo : obtenerModoTipo, calcular);
        $(`#${estado}PopupOverlay`).removeClass("hidden").css("display", "flex");
    });
    $("[data-cerrar-popup], .popup-overlay").on("click", function (event) {
        if (event.target === this) closeMenu();
    });
    $("#filtrarSeleccionarCheckbox").on("change", function () {
        $("#filtrarCheckboxContainer input[data-atributo]").prop("checked", this.checked).trigger("change");
        $(this).next("label").text(this.checked ? "Deseleccionar todo" : "Seleccionar todo");
    });
});

function closeMenu() {
    $(".popup-overlay").addClass("hidden").hide();
}

function restaurarCampos(campos, clave) {
    const guardados = JSON.parse(localStorage.getItem(clave) || "{}");
    for (const [nombre, campo] of Object.entries(campos)) {
        for (const propiedad of ["filtrar", "modo", "valor"]) {
            if (guardados[nombre] && propiedad in guardados[nombre]) {
                campo[propiedad] = guardados[nombre][propiedad];
            }
        }
    }
}

function normalizarNombre(nombre){
    return nombre.replace(/_/g, " ").replace(/ny/, "ñ").replace(/^./, nombre[0].toUpperCase())
}

function normalizarSeleccionProvincias(configuracion) {
    // Translate saved text filters into the equivalent province selection.
    if (!Array.isArray(configuracion.valor)) {
        const texto = String(configuracion.valor || "");
        configuracion.valor = configuracion.opciones.filter(nombre =>
            configuracion.modo === "contains"
                ? nombre.toLocaleLowerCase().includes(texto.toLocaleLowerCase())
                : nombre === texto);
        if (texto && configuracion.modo !== "Todo") {
            configuracion.modo = configuracion.modo === "!=" ? "not in" : "in";
        } else {
            configuracion.modo = "Todo";
        }
    }
}

function selectorProvincias(campo) {
    const resumen = $("<summary>");
    const lista = $("<div>", {class: "opciones-provincias"});
    function actualizar() {
        resumen.text(campo.valor.length ? "Provincias: " + campo.valor.join(", ") : "Seleccionar provincias…");
    }
    for (const nombre of campo.opciones) {
        const casilla = $("<input>", {type: "checkbox", value: nombre})
            .prop("checked", campo.valor.includes(nombre))
            .on("change", function () {
                campo.valor = lista.find(":checked").map((_, el) => el.value).get();
                actualizar();
            });
        lista.append($("<label>").append(casilla, $("<span>").text(nombre.trim())));
    }
    actualizar();
    return $("<details>", {class: "selector-provincias"}).append(resumen, lista)
        .on("keydown", function (event) {
            if (event.key === "Escape") {
                this.open = false;
                resumen.trigger("focus");
            }
        });
}

function clonar(obj) { return JSON.parse(JSON.stringify(obj)); }

/// ------ Instancias de modelos ------ ///
// La clave de cada instancia es "<Modelo>" (la original) o "<Modelo>_<n>" (duplicadas).
// Solo se interpreta como sufijo un "_<dígitos>" al final, por si el modelo tiene "_" en el nombre.
const REGEX_SUFIJO = /_(\d+)$/;
function modeloDeClave(clave)   { return clave.replace(REGEX_SUFIJO, ""); }
function numeroInstancia(clave) { const m = clave.match(REGEX_SUFIJO); return m ? +m[1] : 1; }
function esDuplicado(clave)     { return REGEX_SUFIJO.test(clave); }
function sufijoInstancia(clave) { return esDuplicado(clave) ? ` #${numeroInstancia(clave)}` : ""; }

// Instancia nueva, siempre limpia (todo a false) a partir de la plantilla
function crearInstancia(modelo) {
    contadores[modelo] = (contadores[modelo] || 1) + 1;
    const clave = `${modelo}_${contadores[modelo]}`;
    modelos_filtrar[clave] = clonar(plantilla_modelos[modelo]);
    return clave;
}

function eliminarInstancia(clave) {
    delete modelos_filtrar[clave];
    delete modelos_calcular[clave];
}

// Crea el estado de calcular de las instancias nuevas y
// elimina lo que ya no está seleccionado en filtrar
function sincronizarCalcular() {
    $.each(modelos_filtrar, function (clave, instanciaFiltrar) {
        if (!modelos_calcular[clave]) {
            modelos_calcular[clave] = clonar(plantilla_modelos[modeloDeClave(clave)]);
            for (const campo of Object.values(modelos_calcular[clave].atributos)) {
                Object.assign(campo, {filtrar: false, modo: "", valor: ""});
            }
        }

        const instanciaCalcular = modelos_calcular[clave];
        $.each(instanciaCalcular.atributos, function (nombreAtributo, atributo) {
            if (instanciaFiltrar.atributos[nombreAtributo].filtrar === false) {
                atributo.filtrar = false;
                atributo.modo = "";
                atributo.valor = "";
            }
        });
        instanciaCalcular.filtrar = Object.values(instanciaCalcular.atributos).some(a => a.filtrar);
    });
}

// ¿El input de valor tiene sentido para este modo?
function requiereValor(esCalcular, modo) {
    if (!modo) return false;
    return esCalcular ? modo === "Percentil" : modo !== "Todo";
}

/// ------ Popups de filtrar / calcular ------ ///
function incluirModelos(contenedor, estado, obtenerOperaciones, esCalcular = false){
    contenedor.empty();
    if (esCalcular) sincronizarCalcular();

    // Orden estable: según el catálogo del backend y luego por número de instancia
    const orden = Object.keys(plantilla_modelos);
    const claves = Object.keys(modelos_filtrar).sort((a, b) =>
        orden.indexOf(modeloDeClave(a)) - orden.indexOf(modeloDeClave(b))
        || numeroInstancia(a) - numeroInstancia(b)
    );

    claves.forEach(clave => {
        const bloque = construirBloque(clave, estado, obtenerOperaciones, esCalcular);
        if (bloque) contenedor.append(bloque);
    });
}

// Construye el bloque (modelo + atributos) de UNA instancia
function construirBloque(clave, estado, obtenerOperaciones, esCalcular) {
    const modeloFiltrar = modelos_filtrar[clave];
    // En calcular solo entran las instancias elegidas en filtrar
    if (esCalcular && modeloFiltrar.filtrar === false) return null;
    // En calcular se trabaja sobre su propia copia del estado
    const datosModelo = esCalcular ? modelos_calcular[clave] : modeloFiltrar;
    const nombre = modeloDeClave(clave);

    const divCompleto = $("<div>", {
        "data-modelo": nombre,
        css: {paddingTop: "10px", paddingBottom: "10px", borderBottom: "1px solid gainsboro"}
    });
    const divModelo = $("<div>", {css: {display: "flex", alignItems: "center", width: "100%"}});
    const divCheckear = $("<div>", {css: {display: "flex", alignItems: "center"}});
    const divAtributos = $("<div>", {id: `div_${estado}_${clave}`});

    // $() es un conjunto jQuery vacío: append/prop sobre él no hacen nada
    const idCheckbox = `chk_${estado}_${clave}`;
    const checkbox = esCalcular ? $() : $("<input>", {type: "checkbox", id: idCheckbox, value: clave});
    checkbox.prop("checked", !!datosModelo.filtrar).on("change", function () {
        datosModelo.filtrar = this.checked;
    });
    const label = $("<label>", {
        text: normalizarNombre(nombre) + sufijoInstancia(clave),
        css: {marginLeft: esCalcular ? '0' : '5px', fontWeight: 'bold', cursor: 'pointer', flexGrow: 1}
    });
    if (!esCalcular) label.attr("for", idCheckbox);

    const flechaDesplegable = $('<span>', {text: '▼', css: {cursor: 'pointer', padding: '0 10px', userSelect: 'none'}});
    const divDesplegar = $("<div>", {css: {flexGrow: 1, display: "flex", justifyContent: "flex-end", alignItems: "center", cursor: "pointer", height: "100%", padding: "5px 0"}});

    // Añadir / quitar instancias: solo en el popup de filtrar
    if (!esCalcular && !modeloActual) {
        divDesplegar.append($("<button>", {
            type: "button",   // dentro de un <form>: sin esto haría submit
            text: "＋",
            title: "Añadir otra instancia de este modelo",
            css: {cursor: "pointer", padding: "0 8px"},
            click: function (e) {
                e.stopPropagation();
                const nueva = crearInstancia(nombre);
                const bloque = construirBloque(nueva, estado, obtenerOperaciones, false);
                // Se inserta tras la última instancia de ese mismo modelo
                divCompleto.parent().children()
                    .filter((_, el) => $(el).attr("data-modelo") === nombre)
                    .last().after(bloque);
            }
        }));

        // La instancia original (sin sufijo) no se puede quitar
        if (esDuplicado(clave)) {
            divDesplegar.append($("<button>", {
                type: "button",
                text: "✕",
                title: "Quitar esta instancia",
                css: {cursor: "pointer", padding: "0 8px"},
                click: function (e) {
                    e.stopPropagation();
                    eliminarInstancia(clave);
                    divCompleto.remove();
                }
            }));
        }
    }

    divCheckear.append(checkbox, label);
    divDesplegar.append(flechaDesplegable);
    divModelo.append(divCheckear, divDesplegar);

    $.each(datosModelo.atributos, function (nombreAtributo, propiedades) {
        if (esCalcular && modeloFiltrar.atributos[nombreAtributo].filtrar === false) return true;

        const esId = ["id", "identificador"].includes(nombreAtributo.toLowerCase());
        const divAtrib = $("<div>", {css: {display: "flex", alignItems: "center", marginLeft: "20px", paddingTop: "5px", paddingBottom: "5px", borderBottom: "1px solid gainsboro"}});
        const divOpcionesFiltro = $("<div>", {
            id: `operaciones_${estado}_${clave}_${nombreAtributo}`,
            css: {display: "flex", alignItems: "center"}
        });

        const provincias = !esCalcular && Array.isArray(propiedades.opciones);
        const inputValor = provincias ? selectorProvincias(propiedades) : $("<input>", {
            type: "text",
            id: `val_${estado}_${clave}_${nombreAtributo}`,
            placeholder: "Inserte un valor",
            css: {width: "100px"},
            class: "filtro-select",
            change: function () { propiedades.valor = $(this).val(); }
        });

        const selectModo = $("<select>", {
            id: `modo_${estado}_${clave}_${nombreAtributo}`,
            css: {marginRight: "5px"},
            class: "filtro-select",
            change: function () {
                const modo = $(this).val();
                propiedades.modo = modo;
                inputValor.toggle(requiereValor(esCalcular, modo));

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
        const modos = provincias ? ["Todo", "in", "not in"] : obtenerOperaciones(propiedades.tipo);
        modos.forEach(modo => {
            selectModo.append($('<option>').val(modo).text(({in: "Incluir", "not in": "Excluir"})[modo] || modo));
        });

        // Restaurar lo ya elegido (al reabrir el popup)
        if (propiedades.modo) selectModo.val(propiedades.modo);
        if (!provincias) inputValor.val(propiedades.valor ?? "");
        inputValor.toggle(requiereValor(esCalcular, propiedades.modo));

        divOpcionesFiltro.append(selectModo, inputValor);

        // Checkbox de atributo: solo existe en filtrar
        const idCheckboxAtributo = `chk_${estado}_${clave}_${nombreAtributo}`;
        const checkboxAtrib = esCalcular ? $() : $("<input>", {
            type: "checkbox",
            id: idCheckboxAtributo,
            "data-atributo": nombreAtributo,
            value: nombreAtributo,
            change: function () {
                if (this.checked) {
                    checkbox.prop("checked", true);
                    if (!esId) divOpcionesFiltro.show();
                } else {
                    divOpcionesFiltro.hide();
                    inputValor.val("");
                    if (divAtributos.find("input[data-atributo]:checked").length === 0)
                        checkbox.prop('checked', false);
                }
                datosModelo.filtrar = !!modeloActual || checkbox.prop('checked');
                propiedades.filtrar = this.checked;
            }
        });
        checkboxAtrib.prop("checked", !esCalcular && !!propiedades.filtrar);

        const labelAtrib = $("<label>", {
            text: normalizarNombre(nombreAtributo),
            css: {marginLeft: esCalcular ? '0' : '5px', fontWeight: 'bold', cursor: esCalcular ? 'default' : 'pointer', flexGrow: 1}
        });
        if (!esCalcular) labelAtrib.attr("for", idCheckboxAtributo);

        // En calcular las opciones se ven siempre; en filtrar, al marcar el checkbox
        divOpcionesFiltro.toggle(esCalcular || (!!propiedades.filtrar && !esId));

        divAtrib.append(checkboxAtrib, labelAtrib, divOpcionesFiltro);
        divAtributos.append(divAtrib);
    });

    divCompleto.append(divModelo, divAtributos);

    // En calcular toda la cabecera despliega; en filtrar solo la flecha (el resto es el checkbox)
    (esCalcular ? divModelo : divDesplegar).on('click', function () {
        divAtributos.slideToggle('fast', function () {
            flechaDesplegable.text(divAtributos.is(':visible') ? '▲' : '▼');
        });
    });
    if (modeloActual) divModelo.hide();
    else divAtributos.hide();

    return divCompleto;
}

/// ------ Renderizado de resultados ------ ///
// Construye el bloque (título + tabla + paginación) de UNA instancia
function construirBloqueTabla(clave, propiedades) {
    const filas = propiedades.datos;
    const pag = propiedades.paginacion;

    if (!filas || filas.length === 0) return null;

    const bloqueModelo = $("<div>", {
        "data-clave": clave,
        class: "flex flex-col gap-2 min-w-0 max-w-full",
        css: { flex: "1 1 450px" }
    });

    if (!modeloActual) {
        const tituloLegible = modeloDeClave(clave).replace(/([a-z])([A-Z])/g, '$1 $2') + sufijoInstancia(clave);
        const cabeceraBloque = $("<div>", {
            class: "flex items-center justify-between gap-2",
            css: { flexWrap: "wrap" }
        }).append(
            $("<h2>", {
                text: tituloLegible,
                class: "font-semibold text-base text-font-important-light dark:text-font-important-dark"
            }),
            $("<div>", { class: "flex items-center gap-3" }).append(
                $("<span>", {
                    text: `${filas.length} de ${pag.total} filas`,
                    class: "text-xs text-font-subtle-light dark:text-font-subtle-dark"
                }),
                construirPaginacion(clave, pag)
            )
        );
        bloqueModelo.append(cabeceraBloque);
    }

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
    bloqueModelo.append(wrapperTabla);
    return bloqueModelo;
}

function renderizarTablas(resultados) {
    $("#listado-original").hide();
    if (modeloActual) actualizarPaginadorListado(resultados[modeloActual]?.paginacion);
    const contenedor = $("#contenedor-tablas");
    contenedor.empty();

    let hayResultados = false;

    // Las claves de los resultados son las de instancia: "Pedido", "Pedido_2"...
    $.each(resultados, function (clave, propiedades) {
        const bloque = construirBloqueTabla(clave, propiedades);
        if (!bloque) return;
        hayResultados = true;
        contenedor.append(bloque);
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

/// ------ Paginación independiente por instancia ------ ///
function openPageMenu(elemento) {
    const boton = elemento.getBoundingClientRect();
    const popup = $("#popUpSearch").removeClass("hidden").show();
    const izquierda = boton.left + (boton.width - popup.outerWidth()) / 2;
    popup.css({
        left: Math.max(0, Math.min(izquierda, window.innerWidth - popup.outerWidth())),
        top: Math.max(0, boton.top - popup.outerHeight() - 8)
    });
    $("#paginaInput").trigger("focus");
}

function closePopUpSearch(){
    $("#popUpSearch").addClass('hidden').css('display', 'none');
}

$("#cerrarBuscadorPagina").on("click", closePopUpSearch);
$("#popUpSearch").on("mousedown", function (event) {
    if (event.target === this) closePopUpSearch();
});

$("#buscadorPagina").off("submit").on("submit", function (e) {
    e.preventDefault();

    const input = $("#paginaInput");
    const texto = input.val().trim();
    const valor = Number(texto);

    let error = "";

    if (texto === "") {
        error = "Introduce un número de página";
    } else if (!Number.isSafeInteger(valor)) {
        error = "Introduce un número entero válido";
    } else if (valor < 1) {
        error = "La página debe ser mayor o igual que 1";
    }

    if (error) {
        input[0].setCustomValidity(error);
        input[0].reportValidity();
        return;
    }

    input[0].setCustomValidity("");
    if (ultimaConsulta) {
        cambiarPagina(modeloActual, valor);
    } else {
        const destino = new URL(window.location.href);
        destino.searchParams.set("p", valor);
        window.location.assign(destino);
    }
    closePopUpSearch();
});

$("#paginaInput").on("input", function () {
    this.setCustomValidity("");
});



function botonBuscarPagina() {
    return $("<button>", {
        type: "button", text: "...", class: "px-1", "aria-label": "Buscar página",
        click: function () { openPageMenu(this); }
    });
}

function actualizarPaginadorListado(meta) {
    closePopUpSearch();
    const contenedor = $("#paginacion-original .grow").first().empty();
    const actual = meta?.pagina || 1;
    const totalPaginas = meta?.total_paginas || 1;
    const paginas = new Set([1, totalPaginas]);
    for (let p = Math.max(1, actual - 2); p <= Math.min(totalPaginas, actual + 2); p++) {
        paginas.add(p);
    }
    let anterior = 0;
    for (const p of [...paginas].sort((a, b) => a - b)) {
        if (anterior && p - anterior > 1) {
            contenedor.append(botonBuscarPagina());
        }
        if (p === actual) {
            contenedor.append($("<span>", {
                text: p, "aria-current": "page",
                class: "px-2 py-1 text-primary-600 dark:text-primary-500 font-bold bg-base-100 dark:bg-base-800 rounded"
            }));
        } else {
            contenedor.append($("<a>", {
                text: p, href: "#",
                class: "px-2 py-1 hover:bg-base-200 dark:hover:bg-base-700 hover:text-gray-900 dark:hover:text-gray-100 rounded transition-colors",
                click: function (event) {
                    event.preventDefault();
                    cambiarPagina(modeloActual, p);
                }
            }));
        }
        anterior = p;
    }
    contenedor.append($("<span>", {
        text: `- ${meta?.total || 0} registros`,
        class: "ml-2 font-normal text-gray-400 dark:text-gray-500"
    }));
}

function construirPaginacion(clave, pag) {
    // Con una sola página no hace falta barra
    if (pag.total_paginas <= 1) return $();

    const boton = (texto, titulo, destino, activo) => $("<button>", {
        type: "button",
        text: texto,
        title: titulo,
        disabled: !activo,
        class: "px-2 py-1 border border-base-200 rounded-default dark:border-base-800",
        css: {opacity: activo ? 1 : 0.4, cursor: activo ? "pointer" : "not-allowed"},
        click: () => cambiarPagina(clave, destino)
    });

    return $("<div>", {class: "flex items-center gap-1 text-xs"}).append(
        boton("«", "Primera", 1, pag.tiene_anterior),
        boton("‹", "Anterior", pag.pagina - 1, pag.tiene_anterior),
        $("<span>", {
            text: `${pag.pagina} / ${pag.total_paginas}`,
            class: "px-2 text-font-subtle-light dark:text-font-subtle-dark"
        }),
        boton("›", "Siguiente", pag.pagina + 1, pag.tiene_siguiente),
        boton("»", "Última", pag.total_paginas, pag.tiene_siguiente)
    );
}

function bloqueDe(clave) {
    return $("#contenedor-tablas").children().filter((_, el) => $(el).attr("data-clave") === clave);
}

// Pide al backend SOLO la página de una instancia y reemplaza solo su tabla
function cambiarPagina(clave, nuevaPagina) {
    if (!ultimaConsulta) return;
    const bloque = bloqueDe(clave);
    const activos = bloque.find("button:enabled, input:enabled").prop("disabled", true);   // evita dobles clics mientras carga

    // Se envía únicamente esta instancia, con los filtros/cálculos de la última consulta
    const payload = {
        filtrar: {[clave]: ultimaConsulta.filtrar[clave]},
        calcular: ultimaConsulta.calcular ? {[clave]: ultimaConsulta.calcular[clave] ?? {}} : "",
        paginas: {[clave]: nuevaPagina},
        limite: limite,
    };
    const consulta = ultimaConsulta;
    function success(response) {
        if (consulta !== ultimaConsulta) return;
        if (modeloActual) {
            renderizarTablas(response.resultados);
            return;
        }
        const datos = (response.resultados || {})[clave];
        const nuevo = datos ? construirBloqueTabla(clave, datos) : null;
        if (nuevo) bloque.replaceWith(nuevo);
        else activos.prop("disabled", false);
    }
    pedirDatosBackend(url, payload, success, () => activos.prop("disabled", false));
}

/// ------ Peticiones al backend ------ ///
function pedirDatosBackend(url, payload, success, onError) {
    $.ajax({
        url, method: "POST", contentType: "application/json", dataType: "json",
        headers: {"X-CSRFToken": $("#filtrarForm [name=csrfmiddlewaretoken]").val()},
        data: JSON.stringify(payload), success,
        error: function (respuesta) {
            if (onError) onError();
            alert(respuesta.responseJSON?.error || "No se pudo completar la consulta.");
        }
    });
}

$("#filtrarForm, #calcularForm").on("submit", function (event) {
    event.preventDefault();
    const calcular = this.id === "calcularForm";
    const modelos = calcular ? modelos_calcular : modelos_filtrar;
    for (const modelo of Object.values(modelos)) {
        if (!modelo.filtrar) continue;
        const campos = modelo.atributos;
        for (const [nombre, campo] of Object.entries(campos)) {
            if (campo.filtrar && requiereValor(calcular, campo.modo) && !String(campo.valor ?? "").trim()) {
                alert(`Introduce un valor para ${normalizarNombre(nombre)}.`);
                return;
            }
        }
    }
    if (modeloActual) {
        const campos = modelos[modeloActual].atributos;
        const clave = calcular ? "calcular" : "filtros";
        localStorage.setItem(`${clave}_${modeloActual}`, JSON.stringify(campos));
    }
    const consulta = {filtrar: clonar(modelos_filtrar), calcular: calcular ? clonar(modelos_calcular) : ""};
    pedirDatosBackend(url, {...consulta, limite}, function (response) {
        ultimaConsulta = consulta;
        renderizarTablas(response.resultados);
        if (!calcular) $("#liButtonComparar").toggleClass("hidden", !Object.keys(response.resultados).length);
        closeMenu();
    });
});

function obtenerModoTipo(tipo) {
        switch (tipo) {
                case "IntegerField":
                case "BigIntegerField":
                case "SmallIntegerField":
                case "PositiveIntegerField":
                case "PositiveSmallIntegerField":
                case "PositiveBigIntegerField":
                case "FloatField":
                case "DecimalField":
                case "DateField":
                case "DateTimeField":
                        return ["Todo", ">", "<", "=", "!=", ">=", "<=", "in range"];

                case "BooleanField":
                        return ["Todo", "=", "!="];

                case "CharField":
                case "TextField":
                        return ["Todo", "contains", "=", "!="];

                default:
                        return [];
        }
}

function obtenerCalculoTipo(tipo){
        switch (tipo) {
                case "IntegerField":
                case "BigIntegerField":
                case "SmallIntegerField":
                case "PositiveIntegerField":
                case "PositiveSmallIntegerField":
                case "PositiveBigIntegerField":
                case "FloatField":
                case "DecimalField":
                        return ["Sumatorio", "Media", "Moda", "Mediana", "Percentil", "Agrupar"];

                case "DateField":
                case "DateTimeField":
                        return ["Agrupar"];

                case "BooleanField":
                case "CharField":
                case "TextField":
                        return ["Moda", "Agrupar"];

                default:
                        return ["Agrupar"];
                }
        }
