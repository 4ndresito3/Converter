const urlCatalogo = "{% url 'converter:catalogo_graficos' %}";
const urlDatos = "{% url 'converter:datos_grafico' %}";
const urlTable = "{% url 'converter:API_datos_tabla' %}";

const formulario = document.getElementById("formulario");
const modeloSelect = document.getElementById("modelo");
const tipoSelect = document.getElementById("tipo");
const xSelect = document.getElementById("campo-x");
const atributoX = document.getElementById("atributo-x");
const atributoY = document.getElementById("atributo-y");
const ySelect = document.getElementById("campo-y");
const agregacionSelect = document.getElementById("agregacion");
const contenedorAgregacion = document.getElementById("contenedor-agregacion");
const botonRepresentar = document.getElementById("representar");
const botonTodo = document.getElementById("ver-todo");
const mensaje = document.getElementById("mensaje");

const contenedor = document.getElementById("grafico");
const grafico = echarts.init(contenedor);

const contenedorTabla = document.getElementById("contenedor-tabla");
const cabeceraTabla = document.getElementById("cabecera-tabla");
const cuerpoTabla = document.getElementById("cuerpo-tabla");
const infoPaginacion = document.getElementById("info-paginacion");
const botonAnterior = document.getElementById("pagina-anterior");
const botonSiguiente = document.getElementById("pagina-siguiente");

let paginaActual = 1;
const tamanoPagina = 100;

let modelos = [];
let peticionActual = null;

function mostrarMensaje(texto, error = false) {
    mensaje.textContent = texto;
    mensaje.classList.toggle("error", error);
}

function rellenarSelect(select, opciones, preferido = select.value) {
    select.replaceChildren();

    for (const opcion of opciones) {
        select.add(new Option(opcion.etiqueta, opcion.id));
    }

    if (opciones.some(opcion => opcion.id === preferido)) {
        select.value = preferido;
    }

    select.disabled = opciones.length === 0;
}

function modeloActual() {
    return modelos.find(modelo => modelo.id === modeloSelect.value);
}

function invalidarGrafico() {
    if (peticionActual) {
        peticionActual.abort();
        peticionActual = null;
    }

    grafico.hideLoading();
    grafico.clear();
    botonTodo.hidden = true;
    mostrarMensaje("");
}

function actualizarBotonRepresentar() {
    botonRepresentar.disabled = !(
        modeloSelect.value &&
        tipoSelect.value &&
        xSelect.value &&
        ySelect.value
    );
}

function actualizarAtributos() {
    const campos = modeloActual()?.campos ?? [];
    const tipo = tipoSelect.value;
    const esTabla = tipo === "table";

    const camposX = campos.filter(campo => {

        if (tipo === "table") {
            atributoX.textContent = "Columna 1";
            atributoY.textContent = "Columna 2";
            return true;
        }

        if (tipo === "scatter") {
            atributoX.textContent = "Atributo X / agrupación";
            atributoY.textContent = "Atributo Y / medida";
            return campo.tipo === "numero";
        }

        if (tipo === "line") {
            atributoX.textContent = "Atributo X / agrupación";
            atributoY.textContent = "Atributo Y / medida";
            return campo.tipo === "grupo" && campo.ordenado;
        }

        atributoX.textContent = "Atributo X / agrupación";
        atributoY.textContent = "Atributo Y / medida";
        return campo.tipo === "grupo";
    });

    const camposY = campos.filter(campo =>
        esTabla || campo.tipo === "numero"
    );

    rellenarSelect(xSelect, camposX);
    rellenarSelect(ySelect, camposY);

    // En dispersión, selecciona inicialmente dos medidas distintas.
    if (
        tipo === "scatter" &&
        xSelect.value === ySelect.value &&
        camposY.length > 1
    ) {
        ySelect.value = camposY.find(
            campo => campo.id !== xSelect.value
        ).id;
    }

    contenedorAgregacion.hidden =
        !["bar", "line"].includes(tipo);

    actualizarBotonRepresentar();
}

function actualizarTipos() {
    const campos = modeloActual()?.campos ?? [];

    const hayNumericos = campos.some(c => c.tipo === "numero");
    const hayGrupos = campos.some(c => c.tipo === "grupo");
    const hayOrdenados = campos.some(
        c => c.tipo === "grupo" && c.ordenado
    );

    const tipos = [];

    if (hayNumericos && hayGrupos) {
        tipos.push({ id: "bar", etiqueta: "Barras" });
    }

    if (hayNumericos && hayOrdenados) {
        tipos.push({ id: "line", etiqueta: "Líneas" });
    }

    if (hayNumericos) {
        tipos.push({ id: "scatter", etiqueta: "Dispersión" });
    }

    if (hayNumericos && hayGrupos) {
        tipos.push({ id: "boxplot", etiqueta: "Cajas y bigotes" });
    }

    tipos.push({ id: "table", etiqueta: "Tabla"})

    rellenarSelect(tipoSelect, tipos);
    actualizarAtributos();
}

function pintarTabla(datos) {
    cabeceraTabla.replaceChildren();
    cuerpoTabla.replaceChildren();

    for (const columna of datos.columnas) {
        const th = document.createElement("th");
        th.scope = "col";
        th.textContent = columna.etiqueta;
        cabeceraTabla.appendChild(th);
    }

    const fragmento = document.createDocumentFragment();

    for (const fila of datos.filas) {
        const tr = document.createElement("tr");

        for (const columna of datos.columnas) {
            const td = document.createElement("td");
            const valor = fila[columna.id];

            // Conserva correctamente valores como 0 y false.
            td.textContent = valor == null ? "—" : String(valor);

            tr.appendChild(td);
        }

        fragmento.appendChild(tr);
    }

    cuerpoTabla.appendChild(fragmento);

    paginaActual = datos.pagina;

    infoPaginacion.textContent = datos.total_registros === 0
        ? "Sin resultados"
        : `Página ${datos.pagina} de ${datos.total_paginas}` +
        ` · ${datos.total_registros} registros`;

    botonAnterior.disabled = !datos.hay_anterior;
    botonSiguiente.disabled = !datos.hay_siguiente;
}

async function leerJSON(respuesta) {
    const contenido = respuesta.headers.get("content-type") || "";

    if (!contenido.includes("application/json")) {
        throw new Error(
            "El servidor no ha devuelto JSON. Comprueba la ruta " +
            "del endpoint y si tu sesión sigue activa."
        );
    }

    const datos = await respuesta.json();

    if (!respuesta.ok) {
        throw new Error(datos.error || "Error al consultar el servidor.");
    }

    return datos;
}

async function cargarCatalogo() {
    try {
        const respuesta = await fetch(urlCatalogo);
        const datos = await leerJSON(respuesta);

        modelos = datos.modelos;
        rellenarSelect(modeloSelect, modelos);
        actualizarTipos();

        mostrarMensaje(
            modelos.length
                ? "Selecciona los atributos y pulsa Representar."
                : "No hay modelos disponibles. Revisa APP_LABEL y las exclusiones.",
            modelos.length === 0
        );
    } catch (error) {
        mostrarMensaje(error.message, true);
    }
}
async function cargarPaginaTabla(numeroPagina) {
    if (
        tipoSelect.value !== "table" ||
        !Number.isInteger(numeroPagina) ||
        numeroPagina < 1
    ) {
        return;
    }

    // Evita peticiones simultáneas desde los botones de paginación.
    if (peticionActual) return;

    const estadoAnterior = {
        anteriorDeshabilitado: botonAnterior.disabled,
        siguienteDeshabilitado: botonSiguiente.disabled,
        informacion: infoPaginacion.textContent
    };

    const controlador = new AbortController();
    peticionActual = controlador;

    botonRepresentar.disabled = true;
    botonAnterior.disabled = true;
    botonSiguiente.disabled = true;
    tamano_pagina = 200;

    infoPaginacion.textContent = `Cargando página ${numeroPagina}…`;
    mostrarMensaje("");

    const parametros = new URLSearchParams({
        modelo: modeloSelect.value,
        columna1: xSelect.value,
        columna2: ySelect.value,
        pagina: numeroPagina,
        tamano_pagina: tamanoPagina
    });

    try {
        const respuesta = await fetch(
            `${urlTable}?${parametros}`,
            { signal: controlador.signal }
        );

        console.log("Respuesta de tabla:", {
            urlSolicitada: `${urlTable}?${parametros}`,
            urlFinal: respuesta.url,
            estado: respuesta.status,
            redirigida: respuesta.redirected,
            tipoContenido: respuesta.headers.get("content-type")
        });

        console.log(
            "Contenido recibido:",
            (await respuesta.clone().text()).slice(0, 2000)
        );

        const datos = await leerJSON(respuesta);

        if (peticionActual !== controlador) return;

        // Actualiza filas, paginaActual y botones de navegación.
        pintarTabla(datos);
    } catch (error) {
        if (
            error.name !== "AbortError" &&
            peticionActual === controlador
        ) {
            mostrarMensaje(error.message, true);

            botonAnterior.disabled =
                estadoAnterior.anteriorDeshabilitado;

            botonSiguiente.disabled =
                estadoAnterior.siguienteDeshabilitado;

            infoPaginacion.textContent = cuerpoTabla.children.length
                ? estadoAnterior.informacion
                : "No se pudieron cargar los datos.";
        }
    } finally {
        if (peticionActual === controlador) {
            peticionActual = null;
            actualizarBotonRepresentar();
        }
    }
}

formulario.addEventListener("submit", async event => {
    event.preventDefault();

    invalidarGrafico();

    const tipoSolicitado = tipoSelect.value;
    const esTabla = tipoSolicitado === "table";

    contenedor.hidden = esTabla;
    contenedorTabla.hidden = !esTabla;
    botonTodo.hidden = true;

    mostrarMensaje("");

    if (esTabla) {
        // Nueva consulta: limpiar resultados y cargar la primera página.
        cabeceraTabla.replaceChildren();
        cuerpoTabla.replaceChildren();

        botonAnterior.disabled = true;
        botonSiguiente.disabled = true;

        await cargarPaginaTabla(1);
        return;
    }

    const controlador = new AbortController();
    peticionActual = controlador;

    botonRepresentar.disabled = true;

    grafico.resize();
    grafico.showLoading();

    const parametros = new URLSearchParams({
        modelo: modeloSelect.value,
        x: xSelect.value,
        y: ySelect.value,
        tipo: tipoSolicitado,
        agregacion: agregacionSelect.value
    });

    try {
        const respuesta = await fetch(
            `${urlDatos}?${parametros}`,
            { signal: controlador.signal }
        );

        const datos = await leerJSON(respuesta);

        if (peticionActual !== controlador) return;

        grafico.setOption(datos.opcion, { notMerge: true });
        mostrarMensaje(datos.aviso || "");
        botonTodo.hidden = tipoSolicitado !== "boxplot";
    } catch (error) {
        if (
            error.name !== "AbortError" &&
            peticionActual === controlador
        ) {
            mostrarMensaje(error.message, true);
        }
    } finally {
        if (peticionActual === controlador) {
            peticionActual = null;
            grafico.hideLoading();
            actualizarBotonRepresentar();
        }
    }
});

modeloSelect.addEventListener("change", () => {
    invalidarGrafico();
    actualizarTipos();
});

tipoSelect.addEventListener("change", () => {
    invalidarGrafico();
    actualizarAtributos();
});

for (const select of [xSelect, ySelect, agregacionSelect]) {
    select.addEventListener("change", () => {
        invalidarGrafico();
        actualizarBotonRepresentar();
    });
}

botonTodo.addEventListener("click", () => {
    grafico.setOption({
        dataZoom: [{
            rangeMode: ["percent", "percent"],
            start: 0,
            end: 100
        }]
    });

    mostrarMensaje(
        "Rango completo: los valores extremos pueden comprimir las cajas."
    );
});

botonAnterior.addEventListener("click", () => {
    cargarPaginaTabla(paginaActual - 1);
});

botonSiguiente.addEventListener("click", () => {
    cargarPaginaTabla(paginaActual + 1);
});

new ResizeObserver(() => grafico.resize()).observe(contenedor);

cargarCatalogo();