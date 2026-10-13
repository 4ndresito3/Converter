document.addEventListener("DOMContentLoaded", function() {
    const modeloInput = document.getElementById("id_modelo");
    const displayInput = document.getElementById("id_display"); 
    const filtrosInput = document.getElementById("id_filtros");

    if (modeloInput) {
        modeloInput.addEventListener("change", function(e) {
            const modelName = e.target.value; 
            
            // Si está vacío (por ejemplo, al volver a la opción por defecto), salimos
            if (!modelName) return;
            
            // Forzamos el nombre de tu app
            const appLabel = 'converter';

            // Hacemos la petición a la vista
            fetch(`/api/fields/${appLabel}/${modelName}/`)
            .then(res => res.json())
            .then(data => {
                if (!data.error) {
                    if (displayInput) displayInput.value = JSON.stringify(data.display, null, 4);
                    if (filtrosInput) filtrosInput.value = JSON.stringify(data.filtros, null, 4);
                }
            })
            .catch(err => console.error("Error cargando los datos:", err));
        });
    }
});