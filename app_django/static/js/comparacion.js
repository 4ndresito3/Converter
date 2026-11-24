let ultimaConsulta = null;   // snapshot de filtros/cálculos de lo que hay en pantalla
let url;
let limite = 100;
let plantilla_modelos;       // catálogo original del backend (nunca se modifica)
let modelos_filtrar = {};    // instancias: { "Pedido": {...}, "Pedido_2": {...} }
let modelos_calcular = {};   // mismas claves que modelos_filtrar
const contadores = {};       // último número usado por modelo (no se reutilizan)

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
    plantilla_modelos = JSON.parse(document.getElementById("modelos").textContent);
    // Una instancia por modelo, con el nombre sin sufijo
    modelos_filtrar = clonar(plantilla_modelos);
    console.log(modelos_filtrar);
    url = $("#data-extraction-div").data("url");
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
        if (!modelos_calcular[clave])
            modelos_calcular[clave] = clonar(plantilla_modelos[modeloDeClave(clave)]);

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
    checkbox.prop("checked", !!datosModelo.filtrar);
    const label = $("<label>", {
        text: normalizarNombre(nombre) + sufijoInstancia(clave),
        css: {marginLeft: esCalcular ? '0' : '5px', fontWeight: 'bold', cursor: 'pointer', flexGrow: 1}
    });
    if (!esCalcular) label.attr("for", idCheckbox);

    const flechaDesplegable = $('<span>', {text: '▼', css: {cursor: 'pointer', padding: '0 10px', userSelect: 'none'}});
    const divDesplegar = $("<div>", {css: {flexGrow: 1, display: "flex", justifyContent: "flex-end", alignItems: "center", cursor: "pointer", height: "100%", padding: "5px 0"}});

    // Añadir / quitar instancias: solo en el popup de filtrar
    if (!esCalcular) {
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

        const inputValor = $("<input>", {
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
        obtenerOperaciones(propiedades.tipo).forEach(modo => {
            selectModo.append($('<option>').val(modo).text(modo));
        });

        // Restaurar lo ya elegido (al reabrir el popup)
        if (propiedades.modo) selectModo.val(propiedades.modo);
        inputValor.val(propiedades.valor ?? "");
        inputValor.toggle(requiereValor(esCalcular, propiedades.modo));

        divOpcionesFiltro.append(selectModo, inputValor);

        // Checkbox de atributo: solo existe en filtrar
        const idCheckboxAtributo = `chk_${estado}_${clave}_${nombreAtributo}`;
        const checkboxAtrib = esCalcular ? $() : $("<input>", {
            type: "checkbox",
            id: idCheckboxAtributo,
            value: nombreAtributo,
            change: function () {
                if (this.checked) {
                    checkbox.prop("checked", true);
                    if (!esId) divOpcionesFiltro.show();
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
    divAtributos.hide();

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
    return bloqueModelo;
}

function renderizarTablas(resultados) {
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
    bloque.find("button").prop("disabled", true);   // evita dobles clics mientras carga

    // Se envía únicamente esta instancia, con los filtros/cálculos de la última consulta
    const payload = {
        filtrar: {[clave]: ultimaConsulta.filtrar[clave]},
        calcular: ultimaConsulta.calcular ? {[clave]: ultimaConsulta.calcular[clave] ?? {}} : "",
        paginas: {[clave]: nuevaPagina},
        limite: limite,
    };
    function success(response) {
        const datos = (response.resultados || {})[clave];
        const nuevo = datos ? construirBloqueTabla(clave, datos) : null;
        if (nuevo) bloque.replaceWith(nuevo);
        else bloque.find("button").prop("disabled", false);
    }
    pedirDatosBackend(url, payload, success);
}

/// ------ Peticiones al backend ------ ///
function peticionFiltrarDatos() {
    // Snapshot de lo que se va a mostrar: la paginación posterior usa estos filtros,
    // no lo que el usuario esté editando después en los popups
    const consulta = {filtrar: clonar(modelos_filtrar), calcular: ""};
    const payload = {...consulta, limite: limite};   // sin "paginas": todas en la página 1

    function success(response) {
        console.log(response);
        ultimaConsulta = consulta;
        renderizarTablas(response.resultados);
        const hayModelos = Object.keys(response.resultados || {}).length > 0;
        $("#liButtonComparar").toggleClass("hidden", !hayModelos);
        closeMenu();
    }
    pedirDatosBackend(url, payload, success);
}

function peticionCalcularDatos() {
    const consulta = {filtrar: clonar(modelos_filtrar), calcular: clonar(modelos_calcular)};
    const payload = {...consulta, limite: limite};

    function success(response) {
        console.log(response);
        ultimaConsulta = consulta;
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