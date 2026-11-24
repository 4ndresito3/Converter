function pedirDatosBackend(url, payload, successFunction, 
                                errorFunction = function(error){alert("Ding ding ding! Dummy detected!!111!!!!!!!1!!!!!111!1");}){
        $.ajax({
                url: url,
                data : JSON.stringify(payload),
                contentType: "application/json",
                method : 'post',
                headers: {"X-CSRFToken": $("[name=csrfmiddlewaretoken]").val()},
                dataType : 'json',
                success : successFunction,
                error: errorFunction,
        });
}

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