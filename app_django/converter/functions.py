from .models import *
from django.apps import apps
from django.db import transaction
from django.http import JsonResponse
import pandas as pd
import csv
import re
from decimal import Decimal, ROUND_HALF_UP
from itertools import batched
from tempfile import SpooledTemporaryFile

from .claves_cultivo import CAMPOS_CLAVE_CULTIVO, campo_clave_cultivo, convertir_clave_cultivo

COMPONENTES_IDENTIFICADOR = (
    (("ual_prov",), 2),
    (("ual_cant",), 2),
    (("ual_parr",), 2),
    (("ual_estr",), 2),
    (("ual_segm",), 5),
    (("al_ncues", "ual_ncues"), 4),
)
CODIGOS_CSV = [columna for nombres, _ in COMPONENTES_IDENTIFICADOR for columna in nombres]
# FUNCTIONS GO HERE #
def loggear(tipo, mensaje):
    from .models import Log
    Log.objects.create(tipo=tipo, mensaje=mensaje)

def cargar_diccionarios(apps, schema_editor):
    Diccionarios = apps.get_model("converter", "Diccionarios")
    configuraciones = {
        "ArbolDisperso": {
            "factor_arboles_dispersos": ["ad_factf"],
            "venta_mercado_nacional": ["ad_venmernac"],
            "numero_terreno": ["ad_numt","su_numt"],
            "numero_linea": ["ad_numl"],
            "clave_cultivo": ["rc_clacul"],
            "numero_arboles": ["ad_k604"],
            "cantidad_cosechada": ["ad_k605"],
            "nombre_unidad_cosecha": ["ad_k606"],
            "libras_unidad_cosecha": ["ad_k607"],
            "estado_primario_cosecha": ["ad_k609"],
            "cantidad_vendida": ["ad_k610"],
            "nombre_unidad_venta": ["ad_k611"],
            "libras_unidad_venta": ["ad_k612"],
            "estado_primario_venta": ["ad_k614"],
            "autoconsumo": ["ad_autoconsumo"],
            "clave_cultivo_publicacion": ["ad_clavecu"],
            "produccion_tm": ["ad_prod"],

            "claves_cultivo_un_solo_estado_primario" : ["ad_nclav"],
            "superficie_total_terrenos" : ["su_k202ha"],

            "ventas_ton_metricas_ac" : ["ad_venmeriac"],
            "ventas_ton_metricas_int" : ["ad_venmerint"],


            "ventas_totales": ["ventas","ad_vent","ad_ventas"],
            "total_nacional": ["ad_tn"],
            "factor_expansion": ["fact_exp_fin"],
        },
        "AveCampo": {
            "autoconsumo_declarado_gallos": ["ac_k031211"],
            "autoconsumo_declarado_pollos": ["ac_k031212"],
            "autoconsumo_declarado_patos": ["ac_k031213"],
            "autoconsumo_declarado_pavos": ["ac_k031214"],
            "superficie_cuestionario": ["ac_sup_cuest"],
            "existencia_gallos_gallinas": ["ac_k1201"],
            "existencia_pollos_pollitas": ["ac_k1202"],
            "existencia_patos": ["ac_k1203"],
            "existencia_pavos": ["ac_k1204"],
            "consumo_aves_campo": ["ac_k1210","ac_k0210"],
            "ventas_gallos_gallinas": ["ac_k021211"],
            "ventas_pollos_pollitas": ["ac_k021212"],
            "ventas_patos": ["ac_k021213"],
            "ventas_pavos": ["ac_k021214"],
            "autoconsumo_gallos": ["ac_cons_gallos"],
            "autoconsumo_pollos": ["ac_cons_pollitos"],
            "autoconsumo_patos": ["ac_cons_patos"],
            "autoconsumo_pavos": ["ac_cons_pavos"],
            "produccion_destinos_huevos": ["ac_k1215"],
            "produccion_huevos": ["ac_k1216"],
            "autoconsumo_huevos": ["ac_k1217"],
            "ventas_huevos": ["ac_k1218"],
            "otros_destinos_huevos": ["ac_k1219"],
            "region_sierra": ["ac_trs"],
            "region_costa": ["ac_trc"],
            "region_amazonia": ["ac_tro"],
            "zona_no_delimitada": ["ac_znd","ac_tznd"],
            "total_nacional": ["ac_tn"],
            "total_general": ["ac_total"],
            "ventas_totales_gallos": ["ac_vengayga"],
            "autoconsumo_totales_gallos": ["ac_autogayga"],
            "ventas_totales_pollos": ["ac_venpoypo"],
            "autoconsumo_totales_pollos": ["ac_autopoypo"],
            "ventas_totales_patos": ["ac_venpatos"],
            "autoconsumo_totales_patos": ["ac_autopatos"],
            "ventas_totales_pavos": ["ac_venpavos"],
            "autoconsumo_totales_pavos": ["ac_autopavos"],
            "total_existencia_aves": ["aves_existencia"],
            "total_ventas_aves": ["aves_ventas"],
            "total_autoconsumo_aves": ["aves_autoconsumo"],
            "factor_expansion": ["fact_exp_fin"]
        },
        "AvePlantel": {
            "superficie_cuestionario": ["ap_sup_cuest"],
            "factor_expansion_pollos_huevos": ["factor_pollos_huevos", "fact_exp_fin_pollosaño_huevos"],
            "factor_expansion_pollos_engorde": ["fact_exp_fin_pollos_engorde", "fact_exp_fin_engorde"],
            "actividad_plantel": ["ap_k1221"],

            "capacidad_gallinas_ponedoras": ["ap_capacponedoras"],
            "capacidad_gallinas_reproductoras": ["ap_capacreproductoras"],
            "capacidad_pollos": ["ap_capacpollitos"],
            "capacidad_avestruces": ["ap_capacavestruces"],
            "capacidad_pavos": ["ap_capacpavos"],
            "capacidad_codornices": ["ap_capaccodornices"],

            "existencia_gallinas_ponedoras": ["ap_k1222"],
            "existencia_gallinas_reproductoras": ["ap_k1223"],
            "existencia_pollos": ["ap_k1224"],
            "existencia_avestruces": ["ap_k1225"],
            "existencia_pavos": ["ap_k1226"],
            "existencia_codornices": ["ap_k1227"],

            "total_anual_gallinas_ponedoras": ["ap_ctponedoras"],
            "total_anual_gallinas_reproductoras": ["ap_ctreproductoras"],
            "total_anual_pollos": ["ap_ctpollitos"],
            "total_anual_avestruces": ["ap_ctavestruces"],
            "total_anual_pavos": ["ap_ctpavos"],
            "total_anual_codornices": ["ap_ctcodornices"],

            "vendio_o_consumio_aves": ["ap_k1230"],

            "autoconsumo_gallinas_ponedoras": ["ap_cons_gapo","ap_k061231"],
            "autoconsumo_gallinas_reproductoras": ["ap_cons_gare","ap_k061232"],
            "autoconsumo_pollos": ["ap_cons_polli","ap_k061233"],
            "autoconsumo_avestruces": ["ap_cons_avest","ap_k061234"],
            "autoconsumo_pavos": ["ap_cons_pavos","ap_k061235"],
            "autoconsumo_codornices": ["ap_cons_codor","ap_k061236"],

            "ventas_carne_gallinas_ponedoras": ["ap_vcar_gapo"],
            "ventas_carne_gallinas_reproductoras": ["ap_vcar_gare"],
            "ventas_carne_pollos": ["ap_vcar_polli"],
            "ventas_carne_avestruces": ["ap_vcar_avest"],
            "ventas_carne_pavos": ["ap_vcar_pavos"],
            "ventas_carne_codornices": ["ap_vcar_codor"],

            "ventas_pie_gallinas_ponedoras": ["ap_vpie_gapo"],
            "ventas_pie_gallinas_reproductoras": ["ap_vpie_gare"],
            "ventas_pie_pollos": ["ap_vpie_polli"],
            "ventas_pie_avestruces": ["ap_vpie_avest"],
            "ventas_pie_pavos": ["ap_vpie_pavos"],
            "ventas_pie_codornices": ["ap_vpie_codor"],

            "hubo_produccion_huevos_aves": ["ap_k1237"],
            "produccion_huevos": ["ap_k1238"],
            "autoconsumo_huevos": ["ap_k1239"],
            "ventas_huevos": ["ap_k1240"],
            "otros_destinos_huevos": ["ap_k1241"],
            "meses_recoge_huevos": ["ap_mesesrecoge"],

            "hubo_produccion_huevos_codorniz": ["ap_existe_hcodor"],
            "produccion_huevos_codorniz": ["ap_prod_hcodor"],
            "autoconsumo_huevos_codorniz": ["ap_cons_hcodor"],
            "ventas_huevos_codorniz": ["ap_venta_hcodor"],
            "otros_destinos_huevos_codorniz": ["ap_otros_hcodor"],

            "aplico_vacunacion": ["ap_vacuna_aves"],
            "principal_enfermedad": ["ap_enfermedad_aves"],

            "region_sierra": ["ap_trs"],
            "region_costa": ["ap_trc"],
            "region_amazonia": ["ap_tro"],
            "zona_no_delimitada": ["ap_znd", "ap_tznd"],

            "total_nacional": ["ap_tn"],
            "total_aves": ["ap_total"],

            "numero_aves_vendidas_gallinas_ponedoras": ["ap_k051231"],
            "numero_aves_vendidas_gallinas_reproductoras": ["ap_k051232"],
            "numero_aves_vendidas_pollos": ["ap_k051233"],
            "numero_aves_vendidas_avestruces": ["ap_k051234"],
            "numero_aves_vendidas_pavos": ["ap_k051235"],
            "numero_aves_vendidas_codornices": ["ap_k051236"],

            "ventas_totales_gallinas_ponedoras": ["ap_vengapo"],
            "autoconsumo_total_gallinas_ponedoras": ["ap_autogapo"],

            "ventas_totales_gallinas_reproductoras": ["ap_vengarep"],
            "autoconsumo_total_gallinas_reproductoras": ["ap_autogarep"],

            "ventas_totales_pollos": ["ap_venpoypo"],
            "autoconsumo_total_pollos": ["ap_autopoypo"],

            "ventas_totales_avestruces": ["ap_venavest"],
            "autoconsumo_total_avestruces": ["ap_autoavest"],

            "ventas_totales_pavos": ["ap_venpavos"],
            "autoconsumo_total_pavos": ["ap_autopavos"],

            "ventas_totales_codornices": ["ap_vencodorn"],
            "autoconsumo_total_codornices": ["ap_autocodorn"],

            "total_existencia": ["avesp_existencia"],
            "total_ventas": ["avesp_ventas"],
            "total_autoconsumo": ["avesp_autoconsumo"],

            "factor_expansion": ["fact_exp_fin"],
        },
        "CaracteristicaGeneral": {
            "anio_encuesta": ["anio_encuesta"],
            "codigo_encuesta": ["cod_encuesta"],
            "vive_en_el_predio_la_persona_productora": [
                "cg_vive_predio_pr"
            ],
            "terrenos_dentro_del_segmento": [
                "cg_terredensm"
            ],
            "distancia_de_la_upa_a_la_vivienda": [
                "cg_dista_pre_viv"
            ],
            "sexo": [
                "cg_k100"
            ],
            "edad": [
                "cg_k101"
            ],
            "definicion_segun_cultura_y_costumbres": [
                "cg_se_define"
            ],
            "instruccion_formal": [
                "cg_k102"
            ],
            "seguro_social_campesino": [
                "cg_segsoccam"
            ],
            "dispone_de_computador": [
                "cg_dispo_comp",
                "cg_accesocomp"
            ],
            "dispone_de_telefono_inteligente": [
                "cg_dispo_tlfint"
            ],
            "dispone_de_internet": [
                "cg_dispo_internet",
                "cg_accesointer"
            ],
            "superficie_total": [
                "cg_superficie"
            ],
            "unidad_de_medida_de_los_terrenos": [
                "cg_unidadmedida"
            ],
            "superficie_total_en_hectareas": [
                "sup_ha"
            ],
            "rango_de_edad": [
                "edad_rango"
            ],
            "instruccion_formal_agrupada": [
                "instrucción"
            ],
            "rango_de_tamano_de_upa": [
                "grupo1"
            ],
            "definicion_de_productor": [
                "Productor"
            ],
            #2021
            "cedula_persona_responsable": [
                "cg_codcor"
            ],
            "region_sierra": [
                "ual_trs"
            ],
            "region_costa": [
                "ual_trc"
            ],
            "region_amazonia": [
                "ual_tro"
            ],
            "total_nacional": [
                "ual_tn"
            ],
            #2023
            "observacion_sobre_cedula": [
                "cg_obscedruc"
            ]
        },
        "CultivoPermanente": {
            "tipo_fertilizante_organico_estiercoles": ["cp_tipo1_fo"],
            "descripcion_fertilizante_organico_estiercoles": ["cp_desc1_fo"],
            "tipo_fertilizante_organico_fermentados": ["cp_tipo2_fo"],
            "descripcion_fertilizante_organico_fermentados": ["cp_desc2_fo"],
            "tipo_fertilizante_organico_liquidos": ["cp_tipo3_fo"],
            "descripcion_fertilizante_organico_liquidos": ["cp_desc3_fo"],
            "cantidad_plaguicida_organico_litros": ["cp_litro_po"],
            "cantidad_plaguicida_organico_kilos": ["cp_kilo_po"],
            "cantidad_fertilizante_estiercoles_producido_finca": ["cp_estprofin_fo"],
            "cantidad_fertilizante_estiercoles_comprado": ["cp_estcompra_fo"],
            "cantidad_fertilizante_fermentado_producido_finca": ["cp_ferprofin_fo"],
            "cantidad_fertilizante_fermentado_comprado": ["cp_fercompra_fo"],
            "cantidad_fertilizante_liquido_producido_finca": ["cp_liqprofin_fo"],
            "cantidad_fertilizante_liquido_comprado": ["cp_liqcompra_fo"],
            "cantidad_plaguicida_organico_producido_finca": ["cp_profin_po"],
            "cantidad_plaguicida_organico_comprado": ["cp_compra_po"],
            "precio_compra_fertilizante_organico_liquido": ["cp_liqpreccom_fo"],
            "superficie_plantada_hectareas_calculada": ["cp_k409h"],
            "numero_de_linea": ["cp_numl"],
            "clave_de_cultivo_campo": ["rc_clacul","cp_clacul"],
            "numero_de_terreno": ["cp_numt","su_numt"],
            "condicion_de_cultivo_campo": ["cp_k404"],
            "orden_de_asociamiento": ["cp_k405"],
            "edad_de_la_plantacion_campo": ["cp_k406"],

            "distancia_entre_plantas_1": ["cp_distancia_1"],
            "distancia_entre_plantas_2": ["cp_distancia_2"],
            "semillas_de_mas_uso_campo": ["cp_k408","cp_k408r"],

            "superficie_plantada_hectareas": ["cp_k409ha","cpk409h","cp_k409"],
            "superficie_en_edad_productiva_hectareas": ["cp_k410ha","cp_k410h","cp_k410"],
            "superficie_cosechada_hectareas": ["cp_k411ha","cp_k411h","cp_k411"],
            "razon_de_perdida_de_superficie_campo": ["cp_k412","cp_k412r"],

            "cantidad_cosechada": ["cp_k416"],
            "nombre_de_la_unidad_de_cosecha": ["cp_k417"],
            "equivalencia_en_libras_de_la_unidad_cosechada": ["cp_k418"],
            "estado_primario_de_la_cosecha": ["cp_k420"],
            "afectacion_en_la_produccion": ["cp_afecta_prod"],

            "cantidad_vendida": ["cp_k422"],
            "nombre_de_la_unidad_de_venta": ["cp_k423"],
            "equivalencia_en_libras_de_la_unidad_vendida": ["cp_k424"],
            "estado_primario_de_la_venta": ["cp_k426"],
            "venta_mercado_nacional": ["cp_venmernac"],
            "venta_mercado_internacional": ["cp_venmerint"],
            "venta_destino_centro_de_acopio": ["cp_vencenacop"],

            "autoconsumo": ["cp_rdproven1","cp_rdpr1"],
            "almacenamiento": ["cp_rdproven2","cp_rdpr2"],
            "desperdicio": ["cp_rdproven3","cp_rdpr3"],
            "alimento_para_animales": ["cp_rdproven4","cp_rdpr4"],
            "semilla": ["cp_rdproven5","cp_rdpr5"],
            "otro_destino": ["cp_rdproven6","cp_rdpr6"],

            "sistema_de_drenaje": ["cp_sdrenaje"],
            "porcentaje_que_cubre_el_sistema_de_drenaje": ["cp_psdrenaje"],
            "uso_de_riego": ["cp_riego","cp_k413"],
            "superficie_regada_hectareas": ["cp_superf_regada_ha","cp_superf_regada"],
            "riego_surcos": ["cp_porc_surc"],
            "riego_aspersion": ["cp_porc_aspe"],
            "riego_microaspersion": ["cp_porc_micr"],
            "riego_goteo": ["cp_porc_gote"],
            "riego_nebulizacion": ["cp_porc_nebu"],
            "riego_otro": ["cp_porc_otro"],

            "uso_de_fertilizantes": ["cp_aferti","cp_k414"],
            "uso_de_fertilizantes_organicos": ["cp_forg"],

            "cantidad_de_fertilizante_organico_estiercoles": ["cp_cant1_fo"],
            "unidad_de_medida_estiercoles": ["cp_umed1_fo"],
            "cantidad_de_fertilizante_organico_fermentados": ["cp_cant2_fo"],
            "unidad_de_medida_fermentados": ["cp_umed2_fo"],
            "cantidad_de_fertilizante_organico_liquidos": ["cp_cant3_fo"],
            "unidad_de_medida_liquidos": ["cp_umed3_fo"],

            "uso_de_fertilizantes_quimicos": ["cp_fqui"],
            "cantidad_de_fertilizante_quimicos_npk": ["cp_cantidad_npk_fq"],
            "unidad_de_medida_quimicos_npk": ["cp_umed_npk_fq"],
            "cantidad_de_fertilizante_quimicos_nitrogenado": [
                "cp_cantidad_nit_fq"
            ],
            "unidad_de_medida_quimicos_nitrogenado": ["cp_umed_nit_fq"],
            "cantidad_de_fertilizante_quimicos_fosfatado": ["cp_cantidad_fq"],
            "unidad_de_medida_quimicos_fosfatado": ["cp_umed_fq"],
            "cantidad_de_fertilizante_quimicos_potasico": [
                "cp_cantidad_pot_fq"
            ],
            "unidad_de_medida_quimicos_potasico": ["cp_umed_pot_fq"],

            "uso_de_plaguicidas": ["cp_apliplagui","cp_k415","cp_afito"],
            "uso_de_plaguicidas_organicos": ["cp_porg"],
            "cantidad_de_plaguicida_organico": ["cp_cantidad_po"],
            "unidad_de_medida_plaguicida_organico": ["cp_umed_po"],

            "uso_de_plaguicidas_quimicos": ["cp_pqui"],

            "cantidad_de_plaguicida_quimicos_herbicida": [
                "cp_cantidad_her_pq"
            ],
            "unidad_de_medida_quimicos_herbicida": ["cp_umed_her_pq"],
            "color_de_la_etiqueta_herbicida": ["cp_color_her_pq"],

            "cantidad_de_plaguicida_quimicos_insecticida": [
                "cp_cantidad_ins_pq"
            ],
            "unidad_de_medida_quimicos_insecticida": ["cp_umed_ins_pq"],
            "color_etiqueta_insecticida": ["cp_color_ins_pq"],

            "cantidad_de_plaguicida_quimicos_fungicida": [
                "cp_cantidad_fun_pq"
            ],
            "unidad_de_medida_quimicos_fungicida": ["cp_umed_fun_pq"],
            "color_de_la_etiqueta_fungicida": ["cp_color_fun_pq"],

            "cantidad_de_plaguicida_quimicos_otros": ["cp_cantidad_pq"],
            "unidad_de_medida_quimicos_otros": ["cp_umed_pq"],
            "color_de_la_etiqueta_otros": ["cp_color_pq"],

            "trabajadores_ocasionales_contratados": ["cp_trabocacont","cp_totrabcon"],
            "trabajadores_familiares": ["cp_trabfami"],

            "clave_de_cultivo_publicacion": ["cp_nclavr"],
            "sierra": ["cp_trs"],
            "costa": ["cp_trc"],
            "amazonia": ["cp_tro"],
            "zona_no_delimitada": ["cp_znd","cp_tznd"],
            "total_nacional": ["cp_tn"],
            "produccion_toneladas_metricas": ["cp_prod"],
            "ventas_toneladas_metricas": ["ventas","cp_vent"],

            "superficie_total_perdida": ["superdida","cp_superdida"],
            "perdida_de_superficie_sequia": ["cp_sequia"],
            "perdida_de_superficie_helada": ["cp_helada"],
            "perdida_de_superficie_plagas": ["cp_plagas"],
            "perdida_de_superficie_enfermedades": ["cp_enfermedades"],
            "perdida_de_superficie_inundacion": ["cp_inundacion"],
            "perdida_de_superficie_otra": ["cp_otra"],

            "edad_de_la_superficie": ["cp_edad"],
            "superficie_con_edad_menor_a_10_anos": ["edad1"],
            "superficie_con_edad_de_10_a_20_anos": ["edad2"],
            "superficie_con_edad_mayor_a_20_anos": ["edad3"],

            "superficie_semilla_comun": ["cp_vcomún"],
            "superficie_semilla_mejorada": ["cp_vmejorada"],
            "superficie_semilla_hibrida_nacional": ["cp_vhibrinacio"],
            "superficie_semilla_hibrida_internacional": ["cp_vhibrinterna"],

            "superficie_con_riego": ["cp_sriego"],
            "superficie_con_fertilizantes": ["cp_sufertilizantes"],
            "superficie_con_fitosanitarios": ["cp_sufitosanitario"],
            "condicion_de_cultivo_publicacion": ["nuevacondicion","cp_nuevacondicion"],

            "factor_de_expansion": ["fact_exp_fin"],
            # 2016-2017: nueva clave técnica asignada al cultivo.
            "nueva_clave_de_cultivo": ["cp_nuevaclavecult"],

            # 2016-2022: factores usados para convertir la producción.
            "factor_de_conversion_fresco": ["cp_fconvf"],
            "factor_de_conversion_seco": ["cp_fconvs"],

            # 2017-2018: labores realizadas sobre el cultivo.
            "control_de_maleza": ["cp_control_maleza"],
            "poda": ["cp_poda"],
            "polinizacion": ["cp_polinizacion"],
            "proteccion_del_fruto": ["cp_prot_fruto"],

            # 2018-2021: protección o asistencia agrícola.
            "seguro_agricola": ["cp_seg_agri"],
            "kit_agricola_mag": ["cp_kits_agri"],

            # 2019: valor asociado al seguro agrícola.
            "valor_del_seguro_agricola": ["cp_valor_seg"],

            # 2019: compra de semillas.
            "cantidad_comprada_de_semilla": ["cp_cantcomsemi"],
            "unidad_de_medida_semilla_comprada": ["cp_umedidasemi"],
            "coste_por_unidad_de_semilla": ["cp_costounisemi"],

            # 2019 y 2024: precio medio de la unidad vendida.
            "precio_promedio_unidad": ["cp_preproumed"],

            # 2020: observaciones de otros cultivos permanentes.
            "observaciones_otros_cultivos": ["cp_obsotroscp"],

            # 2023: tipo concreto de abono utilizado.
            "tipo_de_abono_organico_solido": ["cp_abono_fo"],
            "tipo_de_abono_organico_liquido": ["cp_abono_liq"],
            "tipo_de_abono_quimico_npk": ["cp_abono_npk_fq"],
            "tipo_de_abono_quimico_nitrogenado": ["cp_abono_nit_fq"],
            "tipo_de_abono_quimico_fosfatado": ["cp_abono_fq"],
            "tipo_de_abono_quimico_potasico": ["cp_abono_pot_fq"],

            # 2024: desglose de trabajadores contratados por sexo.
            "trabajadores_contratados_hombres": ["cp_trahomcon"],
            "trabajadores_contratados_mujeres": ["cp_tramujcon"],
        },
        "CultivoTransitorio": {
            "tipo_fertilizante_organico_estiercoles": ["ct_tipo1_fo"],
            "descripcion_fertilizante_organico_estiercoles": ["ct_desc1_fo"],
            "tipo_fertilizante_organico_fermentados": ["ct_tipo2_fo"],
            "descripcion_fertilizante_organico_fermentados": ["ct_desc2_fo"],
            "tipo_fertilizante_organico_liquidos": ["ct_tipo3_fo"],
            "descripcion_fertilizante_organico_liquidos": ["ct_desc3_fo"],
            "cantidad_plaguicida_organico_litros": ["ct_litro_po"],
            "cantidad_plaguicida_organico_kilos": ["ct_kilo_po"],
            "cantidad_fertilizante_estiercoles_producido_finca": ["ct_estprofin_fo"],
            "cantidad_fertilizante_estiercoles_comprado": ["ct_estcompra_fo"],
            "cantidad_fertilizante_fermentado_producido_finca": ["ct_ferprofin_fo"],
            "cantidad_fertilizante_fermentado_comprado": ["ct_fercompra_fo"],
            "cantidad_fertilizante_liquido_producido_finca": ["ct_liqprofin_fo"],
            "cantidad_fertilizante_liquido_comprado": ["ct_liqcompra_fo"],
            "cantidad_plaguicida_organico_producido_finca": ["ct_profin_po"],
            "cantidad_plaguicida_organico_comprado": ["ct_compra_po"],
            "rotacion_de_cultivo": ["ct_rotacion", "CT_ROTACION"],
            "superficie_plantada_declarada": ["ct_k510"],
            "superficie_cosechada_declarada": ["ct_k511"],
            "superficie_regada_declarada": ["ct_superf_regada"],
            "factor_de_conversion_fresco": ["ct_fconf", "ct_fconvf"],
            "factor_de_conversion_seco": ["ct_fcons", "ct_fconvs"],
            "deshierbe": ["ct_deshierbe"],
            "aporque": ["ct_aporque"],
            "tutoreo": ["ct_tutoreo"],
            "nueva_clave_de_cultivo": ["ct_nuevaclavecult"],
            "porcentaje_semilla_anterior": ["ct_porsemant"],
            "cantidad_comprada_de_semilla": ["ct_cantsc"],
            "unidad_de_medida_semilla_comprada": ["ct_umedsc"],
            "coste_por_unidad_de_semilla": ["ct_cosunisc"],
            "precio_promedio_unidad": ["ct_preproumed"],
            "seguro_agricola": ["ct_seg_agri"],
            "kit_agricola_mag": ["ct_kits_agri"],
            "destino_despues_cosecha": ["ct_despcosecha"],
            "observaciones_preparacion_suelo": ["ct_obspresuelo"],
            "tipo_de_abono_organico_solido": ["ct_abono_fo"],
            "tipo_de_abono_organico_liquido": ["ct_abono_liq"],
            "tipo_de_abono_quimico_npk": ["ct_abono_npk_fq"],
            "tipo_de_abono_quimico_nitrogenado": ["ct_abono_nit_fq"],
            "tipo_de_abono_quimico_fosfatado": ["ct_abono_fq"],
            "tipo_de_abono_quimico_potasico": ["ct_abono_pot_fq"],
            "trabajadores_contratados_hombres": ["ct_trahomcon"],
            "trabajadores_contratados_mujeres": ["ct_tramujcon"],
            "uso_de_riego_declarado": ["ct_k513"],
            "ventas_toneladas_metricas_cultivo": ["ct_vent"],
            "superficie_perdida_cultivo": ["ct_superdida"],
            "razon_de_perdida_de_superficie_recodificada": ["ct_k512r"],
            "semillas_de_mas_uso_recodificadas": ["ct_k506r"],
            "numero_de_linea": ["ct_numl"],
            "clave_de_cultivo_campo": ["rc_clacul", "ct_clacul"],
            "numero_de_terreno": ["ct_numt", "su_numt"],
            "condicion_de_cultivo_campo": ["ct_k504"],
            "orden_de_asociamiento": ["ct_k505"],
            "preparacion_de_suelo": ["ct_prepa_suelo", "ct_prepara_suelo"],
            "semillas_de_mas_uso_campo": ["ct_k506"],

            "mes_de_siembra": ["ct_k507"],
            "ano_de_siembra": ["ct_k508"],
            "mes_de_cosecha": ["ct_k509"],

            "superficie_plantada_hectareas": ["ct_k510ha", "ct_k510h"],
            "superficie_cosechada_hectareas": ["ct_k511ha", "ct_k511h"],
            "razon_de_perdida_de_superficie_campo": ["ct_k512"],

            "cantidad_cosechada": ["ct_k516"],
            "nombre_de_la_unidad_de_cosecha": ["ct_k517"],
            "equivalencia_en_libras_de_la_unidad_cosechada": ["ct_k518"],
            "estado_primario_de_la_cosecha": ["ct_k520"],
            "afectacion_en_la_produccion": ["ct_afecta_prod"],

            "cantidad_vendida": ["ct_k522"],
            "nombre_de_la_unidad_de_venta": ["ct_k523"],
            "equivalencia_en_libras_de_la_unidad_vendida": ["ct_k524"],
            "estado_primario_de_la_venta": ["ct_k526"],
            "venta_mercado_nacional": ["ct_venmernac"],
            "venta_mercado_internacional": ["ct_venmerint"],
            "venta_destino_centro_de_acopio": ["ct_vencenacop"],

            "autoconsumo": ["ct_rdproven1", "ct_rdpr1"],
            "almacenamiento": ["ct_rdproven2", "ct_rdpr2"],
            "desperdicio": ["ct_rdproven3", "ct_rdpr3"],
            "alimento_para_animales": ["ct_rdproven4", "ct_rdpr4"],
            "semilla": ["ct_rdproven5", "ct_rdpr5"],
            "otro_destino": ["ct_rdproven6", "ct_rdpr6"],

            "sistema_de_drenaje": ["ct_sdrenaje"],
            "porcentaje_que_cubre_el_sistema_de_drenaje": [
                "ct_psdrenaje"
            ],
            "preparacion_del_suelo_utilizada": ["ct_presueuti"],
            "uso_de_riego": ["ct_riego"],
            "superficie_regada_hectareas": ["ct_superf_regada_ha"],
            "riego_surcos": ["ct_porc_surc"],
            "riego_aspersion": ["ct_porc_aspe"],
            "riego_microaspersion": ["ct_porc_micr"],
            "riego_goteo": ["ct_porc_gote"],
            "riego_nebulizacion": ["ct_porc_nebu"],
            "riego_otro": ["ct_porc_otro"],

            "uso_de_fertilizantes": ["ct_aferti", "ct_k514"],
            "uso_de_fertilizantes_organicos": ["ct_forg"],

            "cantidad_de_fertilizante_organico_estiercoles": [
                "ct_cant1_fo"
            ],
            "unidad_de_medida_estiercoles": ["ct_umed1_fo"],
            "cantidad_de_fertilizante_organico_fermentados": [
                "ct_cant2_fo"
            ],
            "unidad_de_medida_fermentados": ["ct_umed2_fo"],
            "cantidad_de_fertilizante_organico_liquidos": [
                "ct_cant3_fo"
            ],
            "unidad_de_medida_liquidos": ["ct_umed3_fo"],

            "uso_de_fertilizantes_quimicos": ["ct_fqui"],
            "cantidad_de_fertilizante_quimicos_npk": [
                "ct_cantidad_npk_fq"
            ],
            "unidad_de_medida_quimicos_npk": ["ct_umed_npk_fq"],
            "cantidad_de_fertilizante_quimicos_nitrogenado": [
                "ct_cantidad_nit_fq"
            ],
            "unidad_de_medida_quimicos_nitrogenado": [
                "ct_umed_nit_fq"
            ],
            "cantidad_de_fertilizante_quimicos_fosfatado": [
                "ct_cantidad_fq"
            ],
            "unidad_de_medida_quimicos_fosfatado": ["ct_umed_fq"],
            "cantidad_de_fertilizante_quimicos_potasico": [
                "ct_cantidad_pot_fq"
            ],
            "unidad_de_medida_quimicos_potasico": ["ct_umed_pot_fq"],

            "uso_de_plaguicidas": ["ct_apliplagui", "ct_k515", "ct_afito"],
            "uso_de_plaguicidas_organicos": ["ct_porg"],
            "cantidad_de_plaguicida_organico": ["ct_cantidad_po"],
            "unidad_de_medida_plaguicida_organico": ["ct_umed_po"],

            "uso_de_plaguicidas_quimicos": ["ct_pqui"],

            "cantidad_de_plaguicida_quimicos_herbicida": [
                "ct_cantidad_her_pq"
            ],
            "unidad_de_medida_quimicos_herbicida": [
                "ct_umed_her_pq"
            ],
            "color_de_la_etiqueta_herbicida": [
                "ct_color_her_pq"
            ],

            "cantidad_de_plaguicida_quimicos_insecticida": [
                "ct_cantidad_ins_pq"
            ],
            "unidad_de_medida_quimicos_insecticida": [
                "ct_umed_ins_pq"
            ],
            "color_etiqueta_insecticida": [
                "ct_color_ins_pq"
            ],

            "cantidad_de_plaguicida_quimicos_fungicida": [
                "ct_cantidad_fun_pq"
            ],
            "unidad_de_medida_quimicos_fungicida": [
                "ct_umed_fun_pq"
            ],
            "color_de_la_etiqueta_fungicida": [
                "ct_color_fun_pq"
            ],

            "cantidad_de_plaguicida_quimicos_otros": [
                "ct_cantidad_pq"
            ],
            "unidad_de_medida_quimicos_otros": ["ct_umed_pq"],
            "color_de_la_etiqueta_otros": ["ct_color_pq"],

            "trabajadores_ocasionales_contratados": [
                "ct_trabocacont"
            , "ct_totrabcon"],
            "trabajadores_familiares": ["ct_trabfami"],

            "piensa_sembrar_el_proximo_cuatrimestre": [
                "ct_piensasem_int"
            ],
            "superficie_intencion_siembra": [
                "ct_supersem_int"
            ],
            "superficie_intencion_siembra_hectareas": [
                "ct_supersemha_int"
            ],
            "mes_intencion_siembra": ["ct_messiem_int"],
            "condicion_cultivo_interna": ["ct_condcult_int"],
            "cultivo_intencion_siembra_1": [
                "ct_codcultiv1_int"
            ],
            "cultivo_intencion_siembra_2": [
                "ct_codcultiv2_int"
            ],

            "produccion_toneladas_metricas": ["ct_prod"],
            "clave_de_cultivo_publicacion": ["ct_nclavr"],

            "sierra": ["ct_trs"],
            "costa": ["ct_trc"],
            "amazonia": ["ct_tro"],
            "zona_no_delimitada": ["ct_znd", "ct_tznd"],
            "total_nacional": ["ct_tn"],

            "superficie_total_perdida": ["superdida"],
            "perdida_de_superficie_sequia": ["ct_sequia"],
            "perdida_de_superficie_helada": ["ct_helada"],
            "perdida_de_superficie_plagas": ["ct_plagas"],
            "perdida_de_superficie_enfermedades": [
                "ct_enfermedades"
            ],
            "perdida_de_superficie_inundacion": ["ct_inundacion"],
            "perdida_de_superficie_otra": ["ct_otra"],

            "superficie_semilla_comun": ["ct_secomun"],
            "superficie_semilla_mejorada": ["ct_semejorada"],
            "superficie_semilla_certificada": ["ct_secertificada"],
            "superficie_semilla_hibrida_nacional": [
                "ct_sehibrinac"
            ],
            "superficie_semilla_hibrida_internacional": [
                "ct_sehibrinter"
            ],

            "superficie_con_riego": ["ct_sriego"],
            "superficie_con_fertilizantes": ["su_fertilizada"],
            "superficie_con_fitosanitarios": ["su_plaguicidas"],

            "ventas_toneladas_metricas": ["Ventas"],
            "condicion_de_cultivo_publicacion": [
                "ct_nuevacondicion"
            ],
            "factor_de_expansion": ["fact_exp_fin"],
        },
        "Empleo": {
            "superficie_declarada": ["eu_superficie"],
            "superficie_cuestionario": ["eu_sup_cuest"],
            "trabajadores_afiliados": ["eu_afiliados"],
            "superficie_hectareas": [
                "eu_superficie_ha"
            ],

            "total_trabajadores": [
                "eu_k1301"
            ],
            "total_hombres": [
                "eu_k1302"
            ],
            "total_mujeres": [
                "eu_k1303"
            ],

            "subtotal_categoria_1": [
                "eu_k1304"
            ],
            "hombres_categoria_1": [
                "eu_k1305"
            ],
            "mujeres_categoria_1": [
                "eu_k1306"
            ],

            "subtotal_categoria_2": [
                "eu_k1307"
            ],
            "hombres_categoria_2": [
                "eu_k1308"
            ],
            "mujeres_categoria_2": [
                "eu_k1309"
            ],

            "subtotal_categoria_3": [
                "eu_k1310"
            ],
            "hombres_categoria_3": [
                "eu_k1311"
            ],
            "mujeres_categoria_3": [
                "eu_k1312"
            ],

            "sierra": [
                "eu_trs"
            ],
            "costa": [
                "eu_trc"
            ],
            "amazonia": [
                "eu_tro"
            ],
            "zona_no_delimitada": [
                "eu_znd"
            , "eu_tznd"],

            "total_nacional": [
                "eu_tn"
            ],
            "factor_expansion": [
                "fact_exp_fin"
            ],
        },
        "FlorPermanente": {
            "tipo_fertilizante_organico_estiercoles": ["fp_tipo1_fo"],
            "descripcion_fertilizante_organico_estiercoles": ["fp_desc1_fo"],
            "tipo_fertilizante_organico_fermentados": ["fp_tipo2_fo"],
            "descripcion_fertilizante_organico_fermentados": ["fp_desc2_fo"],
            "tipo_fertilizante_organico_liquidos": ["fp_tipo3_fo"],
            "descripcion_fertilizante_organico_liquidos": ["fp_desc3_fo"],
            "cantidad_plaguicida_organico_litros": ["fp_litro_po"],
            "cantidad_plaguicida_organico_kilos": ["fp_kilo_po"],
            "cantidad_fertilizante_estiercoles_producido_finca": ["fp_estprofin_fo"],
            "cantidad_fertilizante_estiercoles_comprado": ["fp_estcompra_fo"],
            "cantidad_fertilizante_fermentado_producido_finca": ["fp_ferprofin_fo"],
            "cantidad_fertilizante_fermentado_comprado": ["fp_fercompra_fo"],
            "cantidad_fertilizante_liquido_producido_finca": ["fp_liqprofin_fo"],
            "cantidad_fertilizante_liquido_comprado": ["fp_liqcompra_fo"],
            "cantidad_plaguicida_organico_producido_finca": ["fp_profin_po"],
            "cantidad_plaguicida_organico_comprado": ["fp_compra_po"],
            "tipo_de_abono_organico_solido": ["fp_abono_fo"],
            "tipo_de_abono_organico_liquido": ["fp_abono_liq"],
            "tipo_de_abono_quimico_npk": ["fp_abono_npk_fq"],
            "tipo_de_abono_quimico_nitrogenado": ["fp_abono_nit_fq"],
            "tipo_de_abono_quimico_fosfatado": ["fp_abono_fq"],
            "tipo_de_abono_quimico_potasico": ["fp_abono_pot_fq"],
            "trabajadores_contratados_hombres": ["fp_trahomcon"],
            "trabajadores_contratados_mujeres": ["fp_tramujcon"],
            "superficie_sembrada_declarada": ["fp_k706"],
            "superficie_cosechada_declarada": ["fp_k707"],
            "superficie_regada_declarada": ["fp_superf_regada"],
            "control_de_maleza": ["fp_control_maleza"],
            "precio_compra_fertilizante_quimico": ["fp_preccom_fq"],
            "uso_de_riego_declarado": ["fp_riego_pc"],
            "numero_de_linea": ["fp_numl"],
            "clave_de_cultivo_campo": ["rc_clacul"],
            "numero_de_terreno": ["fp_numt", "su_numt"],
            "condicion_de_cultivo_campo": ["fp_k704"],
            "edad_de_la_plantacion": ["fp_k705"],
            "superficie_sembrada_hectareas": ["fp_k706ha", "fp_k706h"],
            "superficie_cosechada_hectareas": ["fp_k707ha", "fp_k707h"],
            "numero_total_de_plantas": ["fp_k708"],
            "numero_de_tallos_cortados": ["fp_k709"],
            "unidad_de_embalaje": ["fp_k710"],
            "numero_total_de_unidades_de_embalaje_vendidas": ["fp_k711"],
            "tallos_por_unidad_de_embalaje": ["fp_k712"],
            "ventas_mercado_nacional": ["fp_venmernac"],
            "ventas_mercado_internacional": ["fp_venmerint"],
            "preparacion_suelo": ["fp_prepasuelo"],
            "poda": ["fp_poda"],
            "tutoreo": ["fp_tutoreo"],
            "despunte": ["fp_despunte"],
            "uso_de_riego": ["fp_riego"],
            "superficie_regada_hectareas": ["fp_superf_regada_ha"],
            "riego_surcos": ["fp_porc_surc"],
            "riego_aspersion": ["fp_porc_aspe"],
            "riego_microaspersion": ["fp_porc_micr"],
            "riego_goteo": ["fp_porc_gote"],
            "riego_nebulizacion": ["fp_porc_nebu"],
            "riego_otro": ["fp_porc_otro"],
            "observaciones_metodo_riego": ["fp_obsmetrie"],
            "uso_de_fertilizantes": ["fp_aferti", "fp_ferti_pc"],
            "uso_de_fertilizantes_organicos": ["fp_forg"],
            "cantidad_de_fertilizante_organico_estiercoles": ["fp_cant1_fo"],
            "unidad_de_medida_estiercoles": ["fp_umed1_fo"],
            "cantidad_de_fertilizante_organico_fermentados": ["fp_cant2_fo"],
            "unidad_de_medida_fermentados": ["fp_umed2_fo"],
            "cantidad_de_fertilizante_organico_liquidos": ["fp_cant3_fo"],
            "unidad_de_medida_liquidos": ["fp_umed3_fo"],
            "uso_de_fertilizantes_quimicos": ["fp_fqui"],
            "cantidad_de_fertilizante_quimicos_npk": ["fp_cantidad_npk_fq"],
            "unidad_de_medida_quimicos_npk": ["fp_umed_npk_fq"],
            "cantidad_de_fertilizante_quimicos_nitrogenado": [
                "fp_cantidad_nit_fq"
            ],
            "unidad_de_medida_quimicos_nitrogenado": ["fp_umed_nit_fq"],
            "cantidad_de_fertilizante_quimicos_fosfatado": ["fp_cantidad_fq"],
            "unidad_de_medida_quimicos_fosfatado": ["fp_umed_fq"],
            "cantidad_de_fertilizante_quimicos_potasico": [
                "fp_cantidad_pot_fq"
            ],
            "unidad_de_medida_quimicos_potasico": ["fp_umed_pot_fq"],
            "uso_de_plaguicidas": ["fp_apliplagui", "fp_fitos_pc", "fp_afito"],
            "uso_de_plaguicidas_organicos": ["fp_porg"],
            "cantidad_de_plaguicida_organico": ["fp_cantidad_po"],
            "unidad_de_medida_plaguicida_organico": ["fp_umedida_po"],
            "uso_de_plaguicidas_quimicos": ["fp_pqui"],
            "cantidad_de_plaguicida_quimicos_herbicida": [
                "fp_cantidad_her_pq"
            ],
            "unidad_de_medida_quimicos_herbicida": ["fp_umed_her_pq"],
            "color_de_la_etiqueta_herbicida": ["fp_color_her_pq"],
            "cantidad_de_plaguicida_quimicos_insecticida": [
                "fp_cantidad_ins_pq"
            ],
            "unidad_de_medida_quimicos_insecticida": ["fp_umed_ins_pq"],
            "color_de_la_etiqueta_insecticida": ["fp_color_ins_pq"],
            "cantidad_de_plaguicida_quimicos_fungicida": [
                "fp_cantidad_fun_pq"
            ],
            "unidad_de_medida_quimicos_fungicida": ["fp_umed_fun_pq"],
            "color_de_la_etiqueta_fungicida": ["fp_color_fun_pq"],
            "cantidad_de_plaguicida_quimicos_otros": ["fp_cantidad_pq"],
            "unidad_de_medida_quimicos_otros": ["fp_umed_pq"],
            "color_de_la_etiqueta_otros": ["fp_color_pq"],
            "trabajadores_ocasionales_contratados": ["fp_totrabcont", "fp_totrabcon", "fp_trabocacont"],
            "trabajadores_familiares": ["fp_trabfami"],
            "clave_de_cultivo_publicacion": ["fp_clacu"],
            "ventas_full_tabaco": ["fp_full_tabaco"],
            "ventas_tabaco": ["fp_tabaco"],
            "ventas_bonche": ["fp_Bonche"],
            "ventas_bouquet": ["fp_Bouquet"],
            "total_nacional": ["fp_tn"],
            "factor_de_expansion": ["fact_exp_fin"],
        },
        "FlorTransitoria": {
            "tipo_fertilizante_organico_estiercoles": ["ft_tipo1_fo"],
            "descripcion_fertilizante_organico_estiercoles": ["ft_desc1_fo"],
            "tipo_fertilizante_organico_fermentados": ["ft_tipo2_fo"],
            "descripcion_fertilizante_organico_fermentados": ["ft_desc2_fo"],
            "tipo_fertilizante_organico_liquidos": ["ft_tipo3_fo"],
            "descripcion_fertilizante_organico_liquidos": ["ft_desc3_fo"],
            "cantidad_plaguicida_organico_litros": ["ft_litro_po"],
            "cantidad_plaguicida_organico_kilos": ["ft_kilo_po"],
            "cantidad_fertilizante_estiercoles_producido_finca": ["ft_estprofin_fo"],
            "cantidad_fertilizante_estiercoles_comprado": ["ft_estcompra_fo"],
            "cantidad_fertilizante_fermentado_producido_finca": ["ft_ferprofin_fo"],
            "cantidad_fertilizante_fermentado_comprado": ["ft_fercompra_fo"],
            "cantidad_fertilizante_liquido_producido_finca": ["ft_liqprofin_fo"],
            "cantidad_fertilizante_liquido_comprado": ["ft_liqcompra_fo"],
            "cantidad_plaguicida_organico_producido_finca": ["ft_profin_po"],
            "cantidad_plaguicida_organico_comprado": ["ft_compra_po"],
            "tipo_de_abono_organico_solido": ["ft_abono_fo"],
            "tipo_de_abono_organico_liquido": ["ft_abono_liq"],
            "tipo_de_abono_quimico_npk": ["ft_abono_npk_fq"],
            "tipo_de_abono_quimico_nitrogenado": ["ft_abono_nit_fq"],
            "tipo_de_abono_quimico_fosfatado": ["ft_abono_fq"],
            "tipo_de_abono_quimico_potasico": ["ft_abono_pot_fq"],
            "trabajadores_contratados_hombres": ["ft_trahomcon"],
            "trabajadores_contratados_mujeres": ["ft_tramujcon"],
            "superficie_sembrada_declarada": ["ft_k720"],
            "superficie_cosechada_declarada": ["ft_k721"],
            "superficie_regada_declarada": ["ft_superf_regada"],
            "uso_de_riego_declarado": ["ft_riego_pc"],
            "numero_de_linea": ["ft_numl"],
            "clave_de_cultivo_campo": ["rc_clacul"],
            "numero_de_terreno": ["ft_numt", "su_numt"],
            "condicion_de_cultivo_campo": ["ft_k716"],
            "fecha_de_siembra_mes": ["ft_k717"],
            "fecha_de_siembra_ano": ["ft_k718"],
            "mes_de_cosecha": ["ft_k719"],
            "superficie_sembrada_hectareas": ["ft_k720ha", "ft_k720h"],
            "superficie_cosechada_hectareas": ["ft_k721ha", "ft_k721h"],
            "numero_total_de_plantas": ["ft_k722"],
            "numero_de_tallos_cortados": ["ft_k723"],
            "unidad_de_embalaje": ["ft_k724"],
            "numero_total_de_unidades_de_embalaje_vendidas": ["ft_k725"],
            "tallos_por_unidad_de_embalaje": ["ft_k726"],
            "ventas_mercado_nacional": ["ft_venmernac"],
            "ventas_mercado_internacional": ["ft_venmerint"],
            "preparacion_del_suelo": ["ft_prepara_suelo"],
            "poda": ["ft_poda"],
            "tutoreo": ["ft_tutoreo"],
            "despunte": ["ft_despunte"],
            "uso_de_riego": ["ft_riego"],
            "superficie_regada_hectareas": ["ft_superf_regada_ha"],
            "riego_surcos": ["ft_porc_surc"],
            "riego_aspersion": ["ft_porc_aspe"],
            "riego_microaspersion": ["ft_porc_micr"],
            "riego_goteo": ["ft_porc_gote"],
            "riego_nebulizacion": ["ft_porc_nebu"],
            "riego_otro": ["ft_porc_otro"],
            "uso_de_fertilizantes": ["ft_aferti", "ft_ferti_pc"],
            "uso_de_fertilizantes_organicos": ["ft_forg"],
            "cantidad_de_fertilizante_organico_estiercoles": [
                "ft_cant1_fo"
            ],
            "unidad_de_medida_estiercoles": ["ft_umed1_fo"],
            "cantidad_de_fertilizante_organico_fermentados": [
                "ft_cant2_fo"
            ],
            "unidad_de_medida_fermentados": ["ft_umed2_fo"],
            "cantidad_de_fertilizante_organico_liquidos": [
                "ft_cant3_fo"
            ],
            "unidad_de_medida_liquidos": ["ft_umed3_fo"],
            "uso_de_fertilizantes_quimicos": ["ft_fqui"],
            "cantidad_de_fertilizante_quimicos_npk": [
                "ft_cantidad_npk_fq"
            ],
            "unidad_de_medida_quimicos_npk": ["ft_umed_npk_fq"],
            "cantidad_de_fertilizante_quimicos_nitrogenado": [
                "ft_cantidad_nit_fq"
            ],
            "unidad_de_medida_quimicos_nitrogenado": [
                "ft_umed_nit_fq"
            ],
            "cantidad_de_fertilizante_quimicos_fosfatado": [
                "ft_cantidad_fq"
            ],
            "unidad_de_medida_quimicos_fosfatado": ["ft_umed_fq"],
            "cantidad_de_fertilizante_quimicos_potasico": [
                "ft_cantidad_pot_fq"
            ],
            "unidad_de_medida_quimicos_potasico": ["ft_umed_pot_fq"],
            "uso_de_plaguicidas": ["ft_apliplagui", "ft_fitos_pc", "ft_afito"],
            "uso_de_plaguicidas_organicos": ["ft_porg"],
            "cantidad_de_plaguicida_organico": ["ft_cantidad_po"],
            "unidad_de_medida_plaguicida_organico": ["ft_umed_po"],
            "uso_de_plaguicidas_quimicos": ["ft_pqui"],
            "cantidad_de_plaguicida_quimicos_herbicida": [
                "ft_cantidad_her_pq"
            ],
            "unidad_de_medida_quimicos_herbicida": ["ft_umed_her_pq"],
            "color_de_la_etiqueta_herbicida": ["ft_color_her_pq"],
            "cantidad_de_plaguicida_quimicos_insecticida": [
                "ft_cantidad_ins_pq"
            ],
            "unidad_de_medida_quimicos_insecticida": ["ft_umed_ins_pq"],
            "color_de_la_etiqueta_insecticida": ["ft_color_ins_pq"],
            "cantidad_de_plaguicida_quimicos_fungicida": [
                "ft_cantidad_fun_pq"
            ],
            "unidad_de_medida_quimicos_fungicida": ["ft_umed_fun_pq"],
            "color_de_la_etiqueta_fungicida": ["ft_color_fun_pq"],
            "cantidad_de_plaguicida_quimicos_otros": ["ft_cantidad_pq"],
            "unidad_de_medida_quimicos_otros": ["ft_umed_pq"],
            "color_de_la_etiqueta_otros": ["ft_color_pq"],
            "trabajadores_ocasionales_contratados": ["ft_trabocacont", "ft_totrabcon"],
            "trabajadores_familiares": ["ft_trabfami"],
            "clave_de_cultivo_publicacion": ["ft_clacu"],
            "ventas_full_tabaco": ["ft_full_tabaco"],
            "ventas_tabaco": ["ft_tabaco"],
            "ventas_bonche": ["ft_bonche"],
            "ventas_bouquet": ["ft_bouquet"],
            "total_nacional": ["ft_tn"],
            "factor_de_expansion": ["fact_exp_fin"],
        },
        "GanadoOvino": {
            "superficie_declarada": ["gv_superficie"],
            "superficie_cuestionario": ["gv_sup_cuest"],
            "numero_cabezas_k1004": ["gv_k1004"],
            "vendio_ganado": ["gv_k1010"],
            "total_ganado_vendido": ["gv_k1011"],
            "ganado_vendido_menor_6_meses": ["gv_k1012"],
            "ganado_vendido_mayor_6_meses": ["gv_k1013"],
            "total_anual_ganado": ["gv_totanio"],
            "total_anual_ganado_menor_6_meses": ["gv_men6mta", "gv_ta_menosde6"],
            "total_anual_ganado_mayor_6_meses": ["gv_mas6mta", "gv_ta_masde6"],
            "superficie_hectareas": ["gv_superficie_ha"],
            "total_ganado": ["gv_k1001"],
            "ganado_menor_6_meses": ["gv_k1002"],
            "ganado_mayor_6_meses": ["gv_k1003"],
            "sierra": ["gv_trs"],
            "costa": ["gv_trc"],
            "amazonia": ["gv_tro"],
            "zona_no_delimitada": ["gv_znd", "gv_tznd"],
            "total_nacional": ["gv_tn"],
            "factor_expansion": ["fact_exp_fin"],
        },
        "GanadoPorcino": {
            "superficie_declarada": ["gp_superficie"],
            "superficie_cuestionario": ["gp_sup_cuest"],
            "numero_cabezas_k906": ["gp_k906"],
            "tipo_crianza": ["gp_tipo_crianza"],
            "numero_cabezas_vendidas": ["gp_k911"],
            "ganado_vendido_menor_2_meses": ["gp_k912"],
            "ganado_vendido_mayor_2_meses": ["gp_k913"],
            "destino_ganado_vendido": ["gp_destino_cabven"],
            "factor_expansion_anual": ["fact_exp_fin_año"],
            "superficie_hectareas": ["gp_superficie_ha"],

            # Resumen Anual Ganado (Totales Anuales)
            "total_anual_ganado": ["gp_totanio_ntp"],
            "total_anual_ganado_menor_2_meses": ["gp_totanio_men2m"],
            "total_anual_ganado_mayor_2_meses": ["gp_totanio_mas2m"],

            # Inventario Actual
            "total_ganado_actual": ["gp_k901"],
            "ganado_menor_2_meses": ["gp_k902"],
            "ganado_mayor_2_meses": ["gp_k903"],

            # Detalle por Raza
            "total_ganado_por_raza": ["gp_total_por_raza"],
            "ganado_de_raza_pura": ["gp_deraza"],
            "ganado_mestizo": ["gp_mestizo"],
            "ganado_criollo": ["gp_criollo"],

            # Reproducción
            "total_ganado_destinado_reproduccion": ["gp_k907"],
            "machos_reproductores": ["gp_k904"],
            "hembras_reproductoras": ["gp_k905"],
            "forma_de_reproduccion": ["gp_forma_repro"],

            # Alimentación (Porcentajes)
            "porcentaje_alimento_comun": ["gp_porc_alimento"],
            "porcentaje_sobrealimentacion": ["gp_porc_sobrealimentacion"],
            "porcentaje_desechos": ["gp_porc_desechos"],

            # Sanidad y Manejo
            "aplico_vacuna": ["gp_aplico_vacuna"],
            "entidad_que_vacuno": ["gp_entidad_vacuno"],
            "es_plantel_porcino": ["gp_plantporci"],
            "control_de_enfermedades": ["gp_controlenf"],

            # Ventas
            "total_ganado_vendido": ["gp_k910"],

            # Clasificación por Región
            "sierra": ["gp_trs"],
            "costa": ["gp_trc"],
            "amazonia": ["gp_tro"],
            "zona_no_delimitada": ["gp_znd", "gp_tznd"],

            # Variables Estadísticas
            "total_nacional": ["gp_tn"],
            "factor_de_expansion": ["fact_exp_fin"],
        },
        "GanadoVacuno": {
            "superficie_declarada": ["gl_superficie"],
            "superficie_cuestionario": ["gl_sup_cuest"],
            "superficie_crianza_ganado_declarada": ["gl_supcrianza"],
            "observaciones_otra_raza": ["gl_obs_oraza"],
            "superficie_hectareas": ["gl_superficie_ha"],
            "superficie_crianza_ganado_hectareas": ["gl_supcrianza_ha"],

            "terneros_machos_y_hembras": ["gl_ntmyh_ta", "gl_tmhtanio"],
            "total_machos_al_ano": ["gl_totmachos_ta", "gl_submtanio"],
            "total_terneros_al_ano": ["gl_terneros_ta", "gl_terntanio"],
            "total_toretes_al_ano": ["gl_toretes_ta", "gl_toretanio"],
            "total_toros_al_ano": ["gl_toros_ta", "gl_torotanio"],
            "total_hembras_al_ano": ["gl_tothembras_ta", "gl_subhtanio"],
            "total_terneras_al_ano": ["gl_terneras_ta", "gl_ternerasta"],
            "total_vaconas_al_ano": ["gl_vaconas_ta", "gl_vaconasta"],
            "total_vacas_al_ano": ["gl_vacas_ta", "gl_vacasta"],

            "inventario_machos_y_hembras": ["gl_k801"],
            "inventario_total_machos": ["gl_totmachos"],
            "inventario_terneros": ["gl_k802"],
            "inventario_toretes": ["gl_k803"],
            "inventario_toros": ["gl_k804"],
            "inventario_total_hembras": ["gl_tothembras"],
            "inventario_terneras": ["gl_k805"],
            "inventario_vaconas": ["gl_k806"],
            "inventario_vacas": ["gl_k807"],
            "total_ganado": ["gl_k808"],

            "total_ganado_propio": ["gl_k809"],
            "ganado_propio_leche": ["gl_propleche"],
            "ganado_propio_carne": ["gl_propcarne"],
            "ganado_propio_doble_proposito": ["gl_propdoblep"],

            "total_ganado_ajeno": ["gl_k810"],
            "ganado_ajeno_leche": ["gl_ajenleche"],
            "ganado_ajeno_carne": ["gl_ajencarne"],
            "ganado_ajeno_doble_proposito": ["gl_ajendoblep"],
            "ganado_ajeno_no_sabe": ["gl_ajennosabe"],

            "total_machos_hembras_raza": ["gl_totmh_raza"],
            "ganado_brown_swiss": ["gl_brown_raza"],
            "ganado_brahman": ["gl_brahman_raza"],
            "ganado_holstein": ["gl_holstein_raza"],
            "ganado_jersey": ["gl_jersey_raza"],
            "ganado_girolando": ["gl_girolando_raza"],
            "ganado_gyr": ["gl_gyr_raza"],
            "ganado_charolains": ["gl_charolains_raza"],
            "ganado_angus": ["gl_angus_raza"],
            "ganado_mestizo": ["gl_mestizos_raza"],
            "ganado_criollo": ["gl_criollos_raza"],
            "ganado_otra_raza": ["gl_otro_raza"],

            "vacunacion_agrocalidad": ["gl_vacuna"],
            "ganado_vacunado": ["gl_numvacunado"],
            "principal_enfermedad": ["gl_prinenfe"],
            "ganado_enfermo": ["gl_numenfermo"],
            "control_de_enfermedades": ["gl_controlenf"],
            "aplico_otra_vacuna": ["gl_aplico_otra_vacuna"],
            "entidad_que_vacuno": ["gl_entidad_vacuno"],

            "servicios_veterinarios_reproduccion": ["gl_svreproduc"],
            "servicios_veterinarios_procedimientos_quirurgicos": ["gl_svprocquir"],
            "servicios_veterinarios_medicina_preventiva_vacunas": ["gl_svmedprevac"],
            "servicios_veterinarios_medicina_preventiva_parasitos": ["gl_svmedprevparas"],
            "servicios_veterinarios_aplicacion_hormonas": ["gl_svaplihormo"],
            "servicios_veterinarios_otro_tipo": ["gl_svotrotipo"],
            "servicios_veterinarios_otro_descripcion": ["gl_svotrodescr"],

            "alimentacion_pasto": ["gl_porc_pasto"],
            "alimentacion_sobrealimento": ["gl_porc_sobrealimento"],

            "ganado_destinado_a_la_reproduccion": ["gl_numtotal_repro"],
            "machos_destinados_a_la_reproduccion": ["gl_nummachos_reprod"],
            "hembras_destinadas_a_la_reproduccion": ["gl_numhembras_reprod"],
            "reproduccion_de_ganado": ["gl_reprod_ganado"],
            "forma_de_reproduccion_del_ganado": ["gl_formas_repro"],
            "vacas_prenadas": ["gl_numprenadas"],

            "ordeno_vacas": ["gl_k811"],
            "vacas_ordenadas": ["gl_k812"],
            "vacas_ajenas_ordenadas": ["gl_vacajeord"],
            "litros_de_leche_propio": ["gl_k813"],
            "litros_de_leche_ajeno": ["gl_litlecvacaje"],
            "sistema_de_ordeno": ["gl_sistema_ordenio"],

            "venta_de_leche": ["gl_k814"],
            "destino_centro_de_acopio": ["GL_DESCENACOP"],
            "destino_a_la_industria": ["GL_DESINDUS"],
            "destino_otro": ["GL_DESOTRO"],
            "consumo_de_leche": ["gl_k815"],
            "alimentacion_al_balde": ["gl_k816"],
            "procesada_en_los_terrenos": ["gl_k817"],
            "perdida_o_desperdicio_de_leche": ["gl_perdidespe"],
            "destinada_a_otros_fines": ["gl_k818"],
            "venta_de_litro_de_leche": ["gl_litlecven"],

            "sierra": ["gl_trs"],
            "costa": ["gl_trc"],
            "amazonia": ["gl_tro"],
            "zona_no_delimitada": ["gl_znd", "gl_tznd"],

            "total_nacional": ["gl_tn"],
            "total_vacas_ordenadas": ["vacas_ordenadas"],
            "total_litros_de_leche": ["litros_ordeñados"],
            "factor_de_expansion": ["fact_exp_fin"],
        },
        "MovimientoGanado": {
            "numero_de_linea": ["vm_numl"],
            "superficie_hectareas": ["superficie_ha", "vm_sup_ha"],
            "superficie_cuestionario": ["vm_sup_cuest"],
            "destino_ganado_vendido": ["pf_c8_destino_cabven"],
            "machos_y_hembras": ["vm_k821"],
            "terneros": ["vm_k822"],
            "toretes": ["vm_k823"],
            "toros": ["vm_k824"],
            "terneras": ["vm_k825"],
            "vaconas": ["vm_k826"],
            "vacas": ["vm_k827"],
            "sierra": ["vm_trs"],
            "costa": ["vm_trc"],
            "amazonia": ["vm_tro"],
            "zona_no_delimitada": ["vm_znd", "vm_tznd"],
            "total_nacional": ["vm_tn"],
            "total_nacidos_vivos": ["va_nacidos"],
            "subtotal_machos": ["vm_subtmachos"],
            "subtotal_hembras": ["vm_subthembras"],
            "total_de_machos_y_hembras": ["TOTAL"],
            "factor_de_expansion": ["fact_exp_fin"],
        },
        "OtraEspecie": {
            "superficie_declarada": ["oe_superficie"],
            "superficie_cuestionario": ["oe_sup_cuest"],
            "superficie_hectareas": ["oe_superficie_ha"],
            "ganado_asnal": ["oe_k1101"],
            "ganado_caballar": ["oe_k1102"],
            "ganado_mular": ["oe_k1103"],
            "ganado_caprino": ["oe_k1104"],
            "sierra": ["oe_trs"],
            "costa": ["oe_trc"],
            "amazonia": ["oe_tro"],
            "zona_no_delimitada": ["oe_znd", "oe_tznd"],
            "total_nacional": ["oe_tn"],
            "factor_de_expansion": ["fact_exp_fin"],
        },
        "PastoCultivado": {
            "tipo_fertilizante_organico_estiercoles": ["cp_tipo1_fo"],
            "descripcion_fertilizante_organico_estiercoles": ["cp_desc1_fo"],
            "tipo_fertilizante_organico_fermentados": ["cp_tipo2_fo"],
            "descripcion_fertilizante_organico_fermentados": ["cp_desc2_fo"],
            "tipo_fertilizante_organico_liquidos": ["cp_tipo3_fo"],
            "descripcion_fertilizante_organico_liquidos": ["cp_desc3_fo"],
            "cantidad_plaguicida_organico_litros": ["cp_litro_po"],
            "cantidad_plaguicida_organico_kilos": ["cp_kilo_po"],
            "cantidad_fertilizante_estiercoles_producido_finca": ["cp_estprofin_fo"],
            "cantidad_fertilizante_estiercoles_comprado": ["cp_estcompra_fo"],
            "cantidad_fertilizante_fermentado_producido_finca": ["cp_ferprofin_fo"],
            "cantidad_fertilizante_fermentado_comprado": ["cp_fercompra_fo"],
            "cantidad_fertilizante_liquido_producido_finca": ["cp_liqprofin_fo"],
            "cantidad_fertilizante_liquido_comprado": ["cp_liqcompra_fo"],
            "cantidad_plaguicida_organico_producido_finca": ["cp_profin_po"],
            "cantidad_plaguicida_organico_comprado": ["cp_compra_po"],
            "tipo_de_abono_organico_solido": ["cp_abono_fo"],
            "tipo_de_abono_organico_liquido": ["cp_abono_liq"],
            "tipo_de_abono_quimico_npk": ["cp_abono_npk_fq"],
            "tipo_de_abono_quimico_nitrogenado": ["cp_abono_nit_fq"],
            "tipo_de_abono_quimico_fosfatado": ["cp_abono_fq"],
            "tipo_de_abono_quimico_potasico": ["cp_abono_pot_fq"],
            "trabajadores_contratados_hombres": ["cp_trahomcon"],
            "trabajadores_contratados_mujeres": ["cp_tramujcon"],
            "orden_de_asociamiento": ["cp_k405"],
            "edad_de_la_plantacion_campo": ["cp_k406"],
            "distancia_entre_plantas_1": ["cp_distancia_1"],
            "distancia_entre_plantas_2": ["cp_distancia_2"],
            "semillas_de_mas_uso_campo": ["cp_k408"],
            "superficie_en_edad_productiva_hectareas": ["cp_k410ha", "cp_k410h"],
            "superficie_cosechada_hectareas": ["cp_k411ha", "cp_k411h"],
            "razon_de_perdida_de_superficie_campo": ["cp_k412"],
            "cantidad_cosechada": ["cp_k416"],
            "nombre_de_la_unidad_de_cosecha": ["cp_k417"],
            "equivalencia_en_libras_de_la_unidad_cosechada": ["cp_k418"],
            "estado_primario_de_la_cosecha": ["cp_k420"],
            "cantidad_vendida": ["cp_k422"],
            "nombre_de_la_unidad_de_venta": ["cp_k423"],
            "equivalencia_en_libras_de_la_unidad_vendida": ["cp_k424"],
            "estado_primario_de_la_venta": ["cp_k426"],
            "autoconsumo": ["cp_rdpr1"],
            "almacenamiento": ["cp_rdpr2"],
            "desperdicio": ["cp_rdpr3"],
            "alimento_para_animales": ["cp_rdpr4"],
            "semilla": ["cp_rdpr5"],
            "otro_destino": ["cp_rdpr6"],
            "total_nacional": ["cp_tn"],
            "produccion_toneladas_metricas": ["cp_prod"],
            "ventas_toneladas_metricas": ["cp_vent"],
            "superficie_total_perdida": ["cp_superdida"],
            "perdida_de_superficie_sequia": ["cp_sequia"],
            "perdida_de_superficie_helada": ["cp_helada"],
            "perdida_de_superficie_plagas": ["cp_plagas"],
            "perdida_de_superficie_enfermedades": ["cp_enfermedades"],
            "perdida_de_superficie_inundacion": ["cp_inundacion"],
            "perdida_de_superficie_otra": ["cp_otra"],
            "edad_de_la_superficie": ["cp_edad"],
            "superficie_con_edad_menor_a_10_anos": ["edad1"],
            "superficie_con_edad_de_10_a_20_anos": ["edad2"],
            "superficie_con_edad_mayor_a_20_anos": ["edad3"],
            "superficie_semilla_comun": ["cp_vcomún"],
            "superficie_semilla_mejorada": ["cp_vmejorada"],
            "superficie_semilla_hibrida_nacional": ["cp_vhibrinacio"],
            "superficie_semilla_hibrida_internacional": ["cp_vhibrinterna"],
            "superficie_con_riego": ["cp_sriego"],
            "superficie_con_fertilizantes": ["cp_sufertilizantes"],
            "superficie_con_fitosanitarios": ["cp_sufitosanitario"],
            "condicion_de_cultivo_publicacion": ["nuevacondicion", "cp_nuevacondicion"],
            "nueva_clave_de_cultivo": ["cp_nuevaclavecult"],
            "factor_de_conversion_fresco": ["cp_fconvf"],
            "factor_de_conversion_seco": ["cp_fconvs"],
            "control_de_maleza": ["cp_control_maleza"],
            "poda": ["cp_poda"],
            "polinizacion": ["cp_polinizacion"],
            "proteccion_del_fruto": ["cp_prot_fruto"],
            "seguro_agricola": ["cp_seg_agri"],
            "kit_agricola_mag": ["cp_kits_agri"],
            "cantidad_comprada_de_semilla": ["cp_cantcomsemi"],
            "unidad_de_medida_semilla_comprada": ["cp_umedidasemi"],
            "superficie_plantada_declarada": ["cp_k409"],
            "superficie_en_edad_productiva_declarada": ["cp_k410"],
            "superficie_cosechada_declarada": ["cp_k411"],
            "semillas_de_mas_uso_recodificadas": ["cp_k408r"],
            "superficie_perdida_publicacion": ["superdida"],
            "codigo_pasto_raygrass": ["Raygrass"],
            "precio_compra_fertilizante_quimico_npk": ["cp_preccom_npk_fq"],
            "precio_compra_fertilizante_quimico_fosfatado": ["cp_preccom_fos_fq"],
            "uso_de_riego_declarado": ["cp_k413"],
            "superficie_regada_declarada": ["cp_superf_regada"],
            "numero_de_linea": ["cp_numl"],
            "clave_de_cultivo_campo": ["rc_clacul", "cp_clacul"],
            "numero_de_terreno": ["cp_numt", "su_numt"],
            "condicion_de_cultivo_campo": ["cp_k404"],
            "superficie_plantada_hectareas": ["cp_k409ha", "cp_k409h"],

            "sistema_de_drenaje": ["cp_sdrenaje"],
            "porcentaje_cubre_sistema_drenaje": ["cp_psdrenaje"],

            "uso_de_riego": ["cp_riego"],
            "superficie_regada_hectareas": ["cp_superf_regada_ha"],
            "riego_surcos_porcentaje": ["cp_porc_surc"],
            "riego_aspersion_porcentaje": ["cp_porc_aspe"],
            "riego_microaspersion_porcentaje": ["cp_porc_micr"],
            "riego_goteo_porcentaje": ["cp_porc_gote"],
            "riego_nebulizacion_porcentaje": ["cp_porc_nebu"],
            "riego_otro_porcentaje": ["cp_porc_otro"],

            "uso_de_fertilizantes": ["cp_aferti", "cp_k414"],
            "uso_de_fertilizantes_organicos": ["cp_forg"],

            "cantidad_de_fertilizante_organico_estiercoles": ["cp_cant1_fo"],
            "unidad_de_medida_estiercoles": ["cp_umed1_fo"],

            "cantidad_de_fertilizante_organico_fermentados": ["cp_cant2_fo"],
            "unidad_de_medida_fermentados": ["cp_umed2_fo"],

            "cantidad_de_fertilizante_organico_liquidos": ["cp_cant3_fo"],
            "unidad_de_medida_liquidos": ["cp_umed3_fo"],

            "uso_de_fertilizantes_quimicos": ["cp_fqui"],

            "cantidad_de_fertilizante_quimicos_npk": ["cp_cantidad_npk_fq"],
            "unidad_de_medida_quimicos_npk": ["cp_umed_npk_fq"],

            "cantidad_de_fertilizante_quimicos_nitrogenado": ["cp_cantidad_nit_fq"],
            "unidad_de_medida_quimicos_nitrogenado": ["cp_umed_nit_fq"],

            "cantidad_de_fertilizante_quimicos_fosfatado": ["cp_cantidad_fq"],
            "unidad_de_medida_quimicos_fosfatado": ["cp_umed_fq"],

            "cantidad_de_fertilizante_quimicos_potasico": ["cp_cantidad_pot_fq"],
            "unidad_de_medida_quimicos_potasico": ["cp_umed_pot_fq"],

            "uso_de_plaguicidas": ["cp_apliplagui", "cp_k415", "cp_afito"],
            "uso_de_plaguicidas_organicos": ["cp_porg"],

            "cantidad_de_plaguicida_organico": ["cp_cantidad_po"],
            "unidad_de_medida_plaguicida_organico": ["cp_umed_po"],

            "uso_de_plaguicidas_quimicos": ["cp_pqui"],

            "cantidad_de_plaguicida_quimico_herbicida": ["cp_cantidad_her_pq"],
            "unidad_de_medida_quimico_herbicida": ["cp_umed_her_pq"],
            "color_de_etiqueta_herbicida": ["cp_color_her_pq"],

            "cantidad_de_plaguicida_quimico_insecticida": ["cp_cantidad_ins_pq"],
            "unidad_de_medida_quimico_insecticida": ["cp_umed_ins_pq"],
            "color_de_etiqueta_insecticida": ["cp_color_ins_pq"],

            "cantidad_de_plaguicida_quimico_fungicida": ["cp_cantidad_fun_pq"],
            "unidad_de_medida_quimico_fungicida": ["cp_umed_fun_pq"],
            "color_de_etiqueta_fungicida": ["cp_color_fun_pq"],

            "cantidad_de_plaguicida_quimico_otros": ["cp_cantidad_pq"],
            "unidad_de_medida_quimico_otros": ["cp_umed_pq"],
            "color_de_etiqueta_otros": ["cp_color_pq"],

            "trabajadores_ocasionales_contratados": ["cp_trabocacont", "cp_totrabcon"],
            "trabajadores_familiares": ["cp_trabfami"],

            "clave_de_cultivo_publicacion": ["pc_nclavr", "cp_nclavr"],
            "sierra": ["pc_trs", "cp_trs"],
            "costa": ["pc_trc", "cp_trc"],
            "amazonia": ["pc_tro", "cp_tro"],
            "zona_no_delimitada": ["pc_znd", "cp_tznd", "pc_tznd"],

            "codigo_pasto_brachiaria": ["Brachiaria"],
            "codigo_pasto_gramalote": ["Gramalote"],
            "codigo_pasto_miel": ["Pasto_miel"],
            "codigo_pasto_saboya": ["Saboya"],
            "codigo_pasto_otros": ["Otros_pastos"],
            "codigo_pasto_mixto": ["Pasto_mixto"],

            "total_nacional_cadena": ["pc_tn"],
            "total_nacional_numerico": ["Total"],
            "factor_de_expansion": ["fact_exp_fin"],
        },
        "UsoSuelo": {
            "uso_cultivos_permanentes_declarado": ["us_k301"],
            "uso_cultivos_transitorios_declarado": ["us_k302"],
            "uso_barbecho_declarado": ["us_k303"],
            "uso_descanso_declarado": ["us_k304"],
            "uso_pastos_cultivados_declarado": ["us_k305"],
            "uso_pastos_naturales_declarado": ["us_k306"],
            "uso_paramos_declarado": ["us_k307"],
            "uso_montes_y_bosques_naturales_declarado": ["us_k308"],
            "uso_bosques_artificiales_declarado": ["us_k309"],
            "uso_otros_usos_declarado": ["us_k310"],
            "superficie_total_declarada": ["us_k311"],
            "superficie_total_us_hectareas": ["us_k311h"],
            "uso_cultivos_transitorios_y_barbechos_declarado": ["transito"],
            "uso_montes_y_bosques_declarado": ["Montes"],
            "limites_terreno": ["su_limites"],
            "uso_cultivos_permanentes_hectareas_calculadas": ["us_k301h"],
            "uso_descanso_hectareas_calculadas": ["us_k304h"],
            "uso_pastos_cultivados_hectareas_calculadas": ["us_k305h"],
            "uso_pastos_naturales_hectareas_calculadas": ["us_k306h"],
            "uso_paramos_hectareas_calculadas": ["us_k307h"],
            "uso_otros_usos_hectareas_calculadas": ["us_k310h"],
            "uso_cultivos_transitorios_y_barbechos_hectareas_calculadas": ["transiha"],
            "uso_montes_y_bosques_hectareas_calculadas": ["montesha"],
            "uso_montes_y_bosques_naturales_hectareas_calculadas": ["us_k308h"],
            "numero_de_linea": ["su_numl", "us_numl", "SU_NUML"],
            "clave_de_cultivo_campo": ["rc_clacul", "RC_CLACUL"],
            "numero_de_terreno": ["su_numt", "us_numt", "SU_NUMT"],
            "superficie_hectareas": ["su_k202ha", "SU_K202HA"],
            "categoria": ["su_categoria", "SU_CATEGORIA"],
            "forma_de_tenencia": ["su_tenencia", "SU_TENENCIA"],
            "sierra": ["ual_trs", "us_trs"],
            "costa": ["ual_trc", "us_trc"],
            "amazonia": ["ual_tro", "us_tro"],
            "zona_no_delimitada": ["ual_znd", "us_tznd"],
            "uso_cultivos_permanentes_hectareas": ["us_k301ha"],
            "uso_cultivos_transitorios_hectareas": ["us_k302ha", "us_k302h"],
            "uso_barbecho_hectareas": ["us_k303ha", "us_k303h"],
            "uso_descanso_hectareas": ["us_k304ha"],
            "uso_pastos_cultivados_hectareas": ["us_k305ha"],
            "uso_pastos_naturales_hectareas": ["us_k306ha"],
            "uso_paramos_hectareas": ["us_k307ha"],
            "uso_montes_y_bosques_naturales_hectareas": ["us_k308ha"],
            "uso_bosques_artificiales_hectareas": ["us_k309ha", "us_k309h"],
            "uso_otros_usos_hectareas": ["us_k310ha"],
            "uso_cultivos_transitorios_y_barbechos_hectareas": ["us_transiha"],
            "uso_montes_y_bosques_hectareas": ["us_montesha"],
            "superficie_total": ["supertotal"],
            "total_nacional_cadena": ["ual_tn", "us_tn"],
            "factor_de_expansion": ["fact_exp_fin"],
        },
        "VentaGanadoOvino": {
            "ventas_machos_menores_6_meses_camal": ["vgo_mmen6m_c"],
            "ventas_machos_menores_6_meses_feria": ["vgo_mmen6m_f"],
            "ventas_machos_menores_6_meses_intermediario": ["vgo_mmen6m_i"],
            "peso_venta_machos_menores_6_meses": ["vgo_mmen6mpeso", "vgov_pepmmen6m"],
            "unidad_medida_machos_menores_6_meses": ["vgo_mmen6mumed", "vgov_umemmen6m"],
            "ventas_machos_mayores_6_meses_camal": ["vgo_mmas6m_c"],
            "ventas_machos_mayores_6_meses_feria": ["vgo_mmas6m_f"],
            "ventas_machos_mayores_6_meses_intermediario": ["vgo_mmas6m_i"],
            "peso_venta_machos_mayores_6_meses": ["vgo_mmas6mpeso", "vgov_pepmmay6m"],
            "unidad_medida_machos_mayores_6_meses": ["vgo_mmas6mumed", "vgov_umemmay6m"],
            "ventas_hembras_menores_6_meses_camal": ["vgo_hmen6m_c"],
            "ventas_hembras_menores_6_meses_feria": ["vgo_hmen6m_f"],
            "ventas_hembras_menores_6_meses_intermediario": ["vgo_hmen6m_i"],
            "peso_venta_hembras_menores_6_meses": ["vgo_hmen6mpeso", "vgov_pephmen6m"],
            "unidad_medida_hembras_menores_6_meses": ["vgo_hmen6mumed", "vgov_umehmen6m"],
            "ventas_hembras_mayores_6_meses_camal": ["vgo_hmas6m_c"],
            "ventas_hembras_mayores_6_meses_feria": ["vgo_hmas6m_f"],
            "ventas_hembras_mayores_6_meses_intermediario": ["vgo_hmas6m_i"],
            "peso_venta_hembras_mayores_6_meses": ["vgo_hmas6mpeso", "vgov_pephmay6m"],
            "unidad_medida_hembras_mayores_6_meses": ["vgo_hmas6mumed", "vgov_umehmay6m"],
            "total_sacrificados": ["vgo_totsacrif"],
            "total_machos_y_hembras_vendidos": ["vgov_tmacthem"],
            "machos_menores_6_meses": ["vgo_ncventmamen6mes", "vgo_mmen6mtotven", "vgov_ncmmen6m"],
            "machos_mayores_6_meses": ["vgo_ncventmamas6mes", "vgo_mmas6mtotven", "vgov_ncmmay6m"],
            "hembras_menores_6_meses": ["vgo_ncventhemmen6mes", "vgo_hmen6mtotven", "vgov_nchmen6m"],
            "hembras_mayores_6_meses": ["vgo_ncventhemmas6mes", "vgo_hmas6mtotven", "vgov_nchmay6m"],
            "sierra": ["vm_trs"],
            "costa": ["vm_trc"],
            "amazonia": ["vm_tro"],
            "zona_no_delimitada": ["vm_znd"],
            "total_nacional": ["vm_tn"],
            "total_venta_menores": ["vm6m"],
            "total_venta_mayores": ["vmy6m"],
            "total_venta": ["TOTAL"],
            "factor_de_expansion": ["fact_exp_fin"],
        },
        "VentaGanadoPorcino": {
            "ventas_machos_menores_2_meses_camal": ["vgp_mmen2m_c"],
            "ventas_machos_menores_2_meses_feria": ["vgp_mmen2m_f"],
            "ventas_machos_menores_2_meses_intermediario": ["vgp_mmen2m_i"],
            "peso_venta_machos_menores_2_meses": ["vgp_mmen2mpeso", "vgp_pepmmen2m"],
            "unidad_medida_machos_menores_2_meses": ["vgp_mmen2mumed", "vgp_umemmen2m"],
            "ventas_machos_mayores_2_meses_camal": ["vgp_mmas2m_c"],
            "ventas_machos_mayores_2_meses_feria": ["vgp_mmas2m_f"],
            "ventas_machos_mayores_2_meses_intermediario": ["vgp_mmas2m_i"],
            "peso_venta_machos_mayores_2_meses": ["vgp_mmas2mpeso", "vgp_pepmmay2m"],
            "unidad_medida_machos_mayores_2_meses": ["vgp_mmas2mumed", "vgp_umemmay2m"],
            "ventas_hembras_menores_2_meses_camal": ["vgp_hmen2m_c"],
            "ventas_hembras_menores_2_meses_feria": ["vgp_hmen2m_f"],
            "ventas_hembras_menores_2_meses_intermediario": ["vgp_hmen2m_i"],
            "peso_venta_hembras_menores_2_meses": ["vgp_hmen2mpeso", "vgp_pephmen2m"],
            "unidad_medida_hembras_menores_2_meses": ["vgp_hmen2mumed", "vgp_umehmen2m"],
            "ventas_hembras_mayores_2_meses_camal": ["vgp_hmas2m_c"],
            "ventas_hembras_mayores_2_meses_feria": ["vgp_hmas2m_f"],
            "ventas_hembras_mayores_2_meses_intermediario": ["vgp_hmas2m_i"],
            "peso_venta_hembras_mayores_2_meses": ["vgp_hmas2mpeso", "vgp_pephmay2m"],
            "unidad_medida_hembras_mayores_2_meses": ["vgp_hmas2mumed", "vgp_umehmay2m"],
            "factor_expansion_ventas": ["fact_exp_fin_1"],
            "total_machos_y_hembras_vendidos": ["vgp_tmacthem"],
            "ventas_machos_menores_2_meses": ["vgp_ncventmamen2mes", "vgp_mmen2mtotven", "vgp_ncmmen2m"],
            "ventas_machos_mayores_2_meses": ["vgp_ncventmamay2mes", "vgp_mmas2mtotven", "vgp_ncmmay2m"],
            "ventas_hembras_menores_2_meses": ["vgp_ncventhemmen2mes", "vgp_hmen2mtotven", "vgp_nchmen2m"],
            "ventas_hembras_mayores_2_meses": ["vgp_ncventhemay2mes", "vgp_hmas2mtotven", "vgp_nchmay2m"],
            "total_sacrificados": ["vgp_totsacrif"],
            "total_venta_menores": ["ventasm2m"],
            "total_venta_mayores": ["ventasmy2m"],
            "total_venta_general": ["TOTAL"],
            "sierra": ["vm_trs"],
            "costa": ["vm_trc"],
            "amazonia": ["vm_tro"],
            "zona_no_delimitada": ["vm_znd"],
            "total_nacional": ["vm_tn"],
            "factor_de_expansion": ["fact_exp_fin"],
        },
        "VentaGanadoVacuno": {
            # --- 1. Terneros ---
            "ventas_terneros_camal": ["vgv_ncterneros_c"],
            "ventas_terneros_feria": ["vgv_ncterneros_f"],
            "ventas_terneros_intermediario": ["vgv_ncterneros_i"],
            "ventas_terneros": [
                "vgv_ntgv_terneros",  # 2018, 2019
                "vgv_ncmterne",       # 2020-2024
            ],
            "precio_venta_terneros": ["vgv_prvmterne"],
            "peso_venta_terneros": [
                "vgv_pesov_terneros", # 2019
                "vgv_pevmterne",      # 2020-2023
            ],
            "unidad_medida_terneros": [
                "vgv_umed_terneros",  # 2019
                "vgv_ummterne",       # 2020-2023
            ],

            # --- 2. Toretes ---
            "ventas_toretes_camal": ["vgv_nctoretes_c"],
            "ventas_toretes_feria": ["vgv_nctoretes_f"],
            "ventas_toretes_intermediario": ["vgv_nctoretes_i"],
            "ventas_toretes": [
                "vgv_ntgv_toretes",   # 2018, 2019
                "vgv_ncmtoret",       # 2020-2024
            ],
            "precio_venta_toretes": ["vgv_prvmtoret"],
            "peso_venta_toretes": [
                "vgv_pesv_toretes",   # 2019
                "vgv_pevmtoret",      # 2020-2023
            ],
            "unidad_medida_toretes": [
                "vgv_umed_toretes",   # 2019
                "vgv_ummtoret",       # 2020-2023
            ],

            # --- 3. Toros ---
            "ventas_toros_camal": ["vgv_nctoros_c"],
            "ventas_toros_feria": ["vgv_nctoros_f"],
            "ventas_toros_intermediario": ["vgv_nctoros_i"],
            "ventas_toros": [
                "vgv_ntgv_toros",     # 2018, 2019
                "vgv_ncmtoros",       # 2020-2024
            ],
            "precio_venta_toros": ["vgv_prvmtoros"],
            "peso_venta_toros": [
                "vgv_pesv_toros",     # 2019
                "vgv_pevmtoros",      # 2020-2023
            ],
            "unidad_medida_toros": [
                "vgv_umed_toros",     # 2019
                "vgv_ummtoros",       # 2020-2023
            ],

            # --- 4. Terneras ---
            "ventas_terneras_camal": ["vgv_ncterneras_c"],
            "ventas_terneras_feria": ["vgv_ncterneras_f"],
            "ventas_terneras_intermediario": ["vgv_ncterneras_i"],
            "ventas_terneras": [
                "vgv_ntgv_terneras",  # 2018, 2019
                "vgv_nchterne",       # 2020-2024
            ],
            "precio_venta_terneras": ["vgv_prvhterne"],
            "peso_venta_terneras": [
                "vgv_pesv_terneras",  # 2019
                "vgv_pevhterne",      # 2020-2023
            ],
            "unidad_medida_terneras": [
                "vgv_umed_terneras",  # 2019
                "vgv_umhterne",       # 2020-2023
            ],

            # --- 5. Vaconas ---
            "ventas_vaconas_camal": ["vgv_ncvaconas_c"],
            "ventas_vaconas_feria": ["vgv_ncvaconas_f"],
            "ventas_vaconas_intermediario": ["vgv_ncvaconas_i"],
            "ventas_vaconas": [
                "vgv_ntgv_vaconas",   # 2018, 2019
                "vgv_nchvacon",       # 2020-2024
            ],
            "precio_venta_vaconas": ["vgv_prvhvacon"],
            "peso_venta_vaconas": [
                "vgv_pesv_vaconas",   # 2019
                "vgv_pevhvacon",      # 2020-2023
            ],
            "unidad_medida_vaconas": [
                "vgv_umed_vaconas",   # 2019
                "vgv_umhvacon",       # 2020-2023
            ],

            # --- 6. Vacas ---
            "ventas_vacas_camal": ["vgv_ncvacas_c"],
            "ventas_vacas_feria": ["vgv_ncvacas_f"],
            "ventas_vacas_intermediario": ["vgv_ncvacas_i"],
            "ventas_vacas": [
                "vgv_ntgv_vacas",     # 2018, 2019
                "vgv_nchvacas",       # 2020-2024
            ],
            "precio_venta_vacas": ["vgv_prvhvacas"],
            "peso_venta_vacas": [
                "vgv_pesv_vacas",     # 2019
                "vgv_pevhvacas",      # 2020-2023
            ],
            "unidad_medida_vacas": [
                "vgv_umed_vacas",     # 2019
                "vgv_umhvacas",       # 2020-2023
            ],

            # --- 7. Totales y Subtotales ---
            "subtotal_ventas_machos": ["subtotal_machos"],
            "subtotal_ventas_hembras": ["subtotal_hembras"],
            "total_machos_y_hembras_vendidos": [
                "TOTAL",
                "vgv_totmahe",        # 2020-2023
            ],

            # --- 8. Regiones ---
            "sierra": ["vm_trs"],
            "costa": ["vm_trc"],
            "amazonia": ["vm_tro"],
            "zona_no_delimitada": ["vm_znd"],
            "total_nacional": ["vm_tn"],

            # --- 9. Factor de expansión ---
            "factor_de_expansion": ["fact_exp_fin"],
        },
    }

    for modelo, campos in configuraciones.items():
        Diccionarios.objects.update_or_create(
            modelo=modelo,
            defaults={"campos": campos},
        )

def csv_detection(file_name):
    ## Sección obtención tipo y año csvs de 2016-2019 
    try:
        normalized_type = file_name.split("nac")
        type_pre_2020 = normalized_type[0].upper()
        year_pre_2020 = int(normalized_type[-1].split(".")[0])
        return csv_detect_model(type_pre_2020), year_pre_2020
    except ValueError:
        ## Sección obtención tipo y año csvs 2020-present
        normalized_type = file_name.split("_")
        type = normalized_type[1][:-3].upper()
        year = int(normalized_type[-1].split(".")[0])
        return csv_detect_model(type), year

def csv_detect_model(type):
    for model in apps.get_app_config('converter').get_models():
        model_type = "".join(filter(str.isupper,model.__name__))

        if type == "CT" and model.__name__ == "CultivoTransitorio":
            return model
        if type == "EU" and model.__name__ == "Empleo":
            return model
        if type == "GV" and model.__name__ == "GanadoOvino":
            return model
        if type == "GL" and model.__name__ == "GanadoVacuno":
            return model
        if type == "VM" and model.__name__ == "MovimientoGanado":
            return model
        if type == "SU" and model.__name__ == "UsoSuelo":
            return model
        if type == "VGL" and model.__name__ == "VentaGanadoVacuno":
            return model
        if type == model_type and model.__name__ != "Empleo" and model.__name__ != "GanadoOvino":
            return model

def reparar_fila_csv(fila, cabecera):
    #Recover only a missing tab between a scientific identifier and province.
    if len(fila) != len(cabecera) - 1 or cabecera[:2] != ["identificador", "ual_prov"]:
        return None
    coincidencia = re.fullmatch(
        r" *([0-9]+(?:[.,][0-9]+)?[eE][+-]?[0-9]+) +([0-9]{1,2}) *", fila[0]
    )
    if not coincidencia:
        return None
    from .models import Provincias
    identificador, provincia = coincidencia.groups()
    if provincia.zfill(2) not in Provincias.values:
        return None
    reparada = [identificador, provincia, *fila[1:]]
    try:
        # Check every component after shifting the fields, not only the column count.
        resolver_identificador(dict(zip(cabecera, reparada)))
    except ValueError:
        return None
    return reparada


def validar_formato_csv(file_csv, encoding):
    with open(file_csv, encoding=encoding, newline="") as archivo:
        cabecera = next((linea for linea in archivo if linea.strip()), "")
        if not cabecera:
            raise ValueError("El CSV está vacío.")
        candidatos = [
            separador for separador in (";", "\t")
            if len(next(csv.reader([cabecera], delimiter=separador))) > 1
        ]
        if len(candidatos) != 1:
            raise ValueError("No se puede identificar un separador único entre punto y coma y tabulación.")
        separador = candidatos[0]
        archivo.seek(0)
        lector = csv.reader(archivo, delimiter=separador, strict=True)
        columnas = None
        reparaciones = {}
        errores = []
        try:
            for fila in lector:
                if not fila or (len(fila) == 1 and not fila[0].strip()):
                    continue
                if columnas is None:
                    columnas = len(fila)
                    nombres_columnas = [nombre.lower() for nombre in fila]
                    if len(set(nombres_columnas)) != columnas:
                        raise ValueError("Hay cabeceras CSV repetidas al convertirlas a minúsculas.")
                elif len(fila) != columnas:
                    reparada = reparar_fila_csv(fila, nombres_columnas) if separador == "\t" else None
                    if reparada is not None:
                        reparaciones[lector.line_num] = reparada
                    else:
                        errores.append(f"línea {lector.line_num}: {len(fila)} campos")
                        if len(errores) == 10:
                            break
        except csv.Error as error:
            raise ValueError(f"CSV mal formado en la línea {lector.line_num}: {error}") from error
        if errores:
            raise ValueError(
                f"CSV mal separado: se esperaban {columnas} campos por fila; "
                + "; ".join(errores) + ". Corrige el archivo antes de importarlo."
            )
    return separador, nombres_columnas, reparaciones


def parsear_csv(file_csv):
    columnas_codigo = {"identificador", *CODIGOS_CSV}
    for encoding in ("utf-8-sig", "latin1"):
        try:
            separador, nombres_columnas, reparaciones = validar_formato_csv(file_csv, encoding)
            opciones = {
                "sep": separador, "decimal": ",", "na_values": [" ", ""],
                "encoding": encoding, "names": nombres_columnas, "header": 0,
                "dtype": {columna: "string" for columna in columnas_codigo},
            }
            if reparaciones:
                # Keep the original untouched; only the parser consumes this corrected copy.
                with SpooledTemporaryFile(mode="w+", encoding=encoding, newline="", max_size=8 * 1024 * 1024) as corregido:
                    escritor = csv.writer(corregido, delimiter=separador)
                    with open(file_csv, encoding=encoding, newline="") as original:
                        lector = csv.reader(original, delimiter=separador, strict=True)
                        for fila in lector:
                            escritor.writerow(reparaciones.get(lector.line_num, fila))
                    corregido.seek(0)
                    data_frame = pd.read_csv(corregido, **opciones)
            else:
                data_frame = pd.read_csv(file_csv, **opciones)
            break
        except UnicodeDecodeError:
            if encoding == "latin1":
                raise
    if reparaciones:
        lineas = ", ".join(str(numero) for numero in list(reparaciones)[:20])
        loggear("INFO", f"{file_csv.stem} - Reparadas {len(reparaciones)} filas: separador entre Identificador y ual_prov (líneas {lineas}). Original sin modificar.")
    loggear("INFO", f"{file_csv.stem} - Primera columna: {repr(data_frame.columns[0])}")
    return data_frame

def resolver_identificador(linea):
    original = linea.get("identificador")
    codigo = "" if pd.isna(original) else str(original).strip()
    if codigo and codigo.isascii() and codigo.isdigit():
        return codigo
    partes = []
    for nombres, longitud in COMPONENTES_IDENTIFICADOR:
        valor = next((linea[nombre] for nombre in nombres
                    if nombre in linea and not pd.isna(linea[nombre])
                    and str(linea[nombre]).strip()), None)
        texto = "" if valor is None else str(valor).strip()
        if not texto or not texto.isascii() or not texto.isdigit() or len(texto) > longitud:
            raise ValueError(
                f"Identificador no válido ({codigo!r}): no se puede reconstruir; "
                f"{' / '.join(nombres)} debe contener un entero de hasta {longitud} dígitos."
            )
        partes.append(texto.zfill(longitud))
    return "".join(partes)


def preparar_identificadores(data_frame):
    codigos = []
    for numero, valores in enumerate(data_frame.itertuples(index=False, name=None), start=2):
        try:
            codigos.append(resolver_identificador(dict(zip(data_frame.columns, valores))))
        except ValueError as error:
            raise ValueError(f"Registro CSV {numero - 1}: {error}") from error
    data_frame = data_frame.copy()
    data_frame["identificador"] = codigos
    return data_frame.drop(columns=CODIGOS_CSV, errors="ignore")

def crear_mapa_alias(modelo):
    mapa = {}

    for campo_modelo, alias in modelo.get_lista_alias().items():
        for nombre in alias:
            nombre = nombre.lower()

            if nombre in mapa:
                loggear("ERROR",f"Campo repetido: {nombre} en {str(modelo)}")

            mapa[nombre] = campo_modelo

    return mapa

def normalizar_dataframe(dataframe,mapa_alias):
    dataframe = dataframe.copy()

    columnas_renombradas = {
        columna: mapa_alias[columna]
        for columna in dataframe.columns
        if columna in mapa_alias
    }

    return dataframe.rename(columns=columnas_renombradas)

def obtener_campos_importables(modelo):
    return {
        campo.name
        for campo in modelo._meta.concrete_fields
        if not campo.primary_key
        and campo.name != "identificador" and campo.name != "anyo"
    }

def convertir_booleano_encuesta(valor):
    if pd.isna(valor) or (isinstance(valor, str) and not valor.strip()):
        return None

    if isinstance(valor, bool):
        return valor

    valor = str(valor).strip()

    if valor in {"1", "1.0"}:
        return True

    if valor in {"SI","SÍ","si","sí"}:
        return True

    if valor in {"2", "2.0"}:
        return False

    if valor in {"NO","no","No"}:
        return False

    if valor in {"0", "0.0"}:
        return False

    raise ValueError(
        f"Valor booleano de encuesta no válido: {valor}"
    )

def crear_identificadores_en_lote(codigos):
    from .models import (
        Canton, Estrato, Segmento, Parroquia,
        Provincias, Identificador,
    )
    # Identificadores que ya existen
    identificadores = Identificador.objects.in_bulk(
        codigos,
        field_name="codigo",
    )

    codigos_faltantes = set(codigos) - identificadores.keys()

    if not codigos_faltantes:
        return identificadores

    # Cargamos las tablas auxiliares una sola vez
    cantones = {
        (canton.provincia, canton.codigo): canton
        for canton in Canton.objects.all()
    }

    estratos = {
        estrato.codigo: estrato
        for estrato in Estrato.objects.all()
    }

    segmentos = {
        (segmento.estrato_id, segmento.codigo): segmento
        for segmento in Segmento.objects.all()
    }

    parroquias = {
        (parroquia.canton_id, parroquia.codigo): parroquia
        for parroquia in Parroquia.objects.all()
    }

    nuevos_identificadores = []

    for codigo in codigos_faltantes:
        provincia_codigo = codigo[:2]

        provincia = (
            provincia_codigo
            if provincia_codigo in Provincias.values
            else Provincias.ZONAS_NO_DELIMITADAS
        )

        codigo_canton = codigo[2:4]
        codigo_parroquia = codigo[4:6]
        codigo_estrato = codigo[6:8]
        codigo_segmento = codigo[8:13]
        numero_cuestionario = codigo[13:]

        # Cantón
        clave_canton = (provincia, codigo_canton)
        canton = cantones.get(clave_canton)

        if canton is None:
            canton = Canton.objects.create(
                codigo=codigo_canton,
                provincia=provincia,
            )
            cantones[clave_canton] = canton

        # Estrato
        estrato = estratos.get(codigo_estrato)

        if estrato is None:
            estrato = Estrato.objects.create(
                codigo=codigo_estrato,
                descripcion="",
            )
            estratos[codigo_estrato] = estrato

        # Segmento
        clave_segmento = (estrato.pk, codigo_segmento)
        segmento = segmentos.get(clave_segmento)

        if segmento is None:
            segmento = Segmento.objects.create(
                codigo=codigo_segmento,
                estrato=estrato,
            )
            segmentos[clave_segmento] = segmento

        # Parroquia
        clave_parroquia = (canton.pk, codigo_parroquia)
        parroquia = parroquias.get(clave_parroquia)

        if parroquia is None:
            parroquia = Parroquia.objects.create(
                codigo=codigo_parroquia,
                canton=canton,
            )
            parroquias[clave_parroquia] = parroquia

        identificador = Identificador(
            codigo=codigo,
            provincia=provincia,
            canton=canton,
            parroquia=parroquia,
            estrato=estrato,
            segmento=segmento,
            n_cuestionario=numero_cuestionario,
        )

        nuevos_identificadores.append(identificador)

    Identificador.objects.bulk_create(
        nuevos_identificadores,
        batch_size=2000,
    )

    identificadores.update({
        identificador.codigo: identificador
        for identificador in nuevos_identificadores
    })

    return identificadores

def get_valor_default(campo):
    if issubclass(campo, models.CharField):
        return '-'
    elif issubclass(campo, models.BooleanField):
        return False
    return -1

def insertar_filas_nuevas(modelo, filas, year):
    campos = [campo for campo in modelo._meta.concrete_fields if not campo.primary_key]
    nombres = [campo.attname for campo in campos]
    escalas = {
        campo.attname: Decimal(1).scaleb(-campo.decimal_places)
        for campo in campos if isinstance(campo, models.DecimalField)
    }
    claves_cultivo = {
        indice: campo.name for indice, campo in enumerate(campos)
        if campo.name in CAMPOS_CLAVE_CULTIVO
    }
    for lote in batched(filas, 500):
        nuevas = {}
        for fila in lote:
            valores = []
            for campo in campos:
                valor = campo.get_prep_value(getattr(fila, campo.attname))
                if campo.attname in escalas and valor is not None:
                    valor = valor.quantize(escalas[campo.attname], rounding=ROUND_HALF_UP)
                    setattr(fila, campo.attname, valor)
                valores.append(valor)
            nuevas.setdefault(tuple(valores), fila)

        codigos = {fila.identificador_id for fila in lote}
        existentes = modelo.objects.filter(anyo=year, identificador_id__in=codigos)
        if claves_cultivo:
            coincidencias = set()
            actualizaciones = []
            for pk, *valores in existentes.values_list("pk", *nombres).iterator(chunk_size=500):
                modificada = False
                for indice in claves_cultivo:
                    convertido = convertir_clave_cultivo(valores[indice])
                    if convertido != valores[indice]:
                        valores[indice] = convertido
                        modificada = True

                clave = tuple(valores)
                if clave in nuevas:
                    coincidencias.add(clave)
                    if modificada:
                        # Una recarga sustituye las claves antiguas de las filas que coinciden.
                        actualizaciones.append(modelo(pk=pk, **{
                            campo: valores[indice] for indice, campo in claves_cultivo.items()
                        }))

            if actualizaciones:
                modelo.objects.bulk_update(actualizaciones, list(claves_cultivo.values()), batch_size=500)
            for clave in coincidencias:
                del nuevas[clave]
        else:
            for valores in existentes.values_list(*nombres).iterator(chunk_size=500):
                nuevas.pop(valores, None)
        modelo.objects.bulk_create(nuevas.values(), batch_size=500)


def cargar_csv(file_csv,modelo,year):
    from .models import Diccionarios

    data_frame = parsear_csv(file_csv)
    data_frame = preparar_identificadores(data_frame)
    campos_modelo = obtener_campos_importables(modelo)
    mapa_alias = crear_mapa_alias(modelo)
    for columna in data_frame.columns:
        if columna not in mapa_alias:
            campo = campo_clave_cultivo(columna, campos_modelo)
            if campo is not None:
                mapa_alias[columna] = campo
    data_frame = normalizar_dataframe(data_frame, mapa_alias)
    campos_disponibles = campos_modelo.intersection(data_frame.columns)
    campos_cultivo = CAMPOS_CLAVE_CULTIVO & campos_disponibles

    campos_booleanos = {
        campo.name for campo in modelo._meta.concrete_fields
        if isinstance(campo, models.BooleanField)
    }
    data_frame = data_frame.fillna({
        campo: 0 for campo in campos_disponibles - campos_booleanos - campos_cultivo
    })
    lineas = data_frame.to_dict(orient="records")
    codigos = {
        str(linea["identificador"]).strip()
        for linea in lineas
    }
    with transaction.atomic():
        # Serializa la comprobación y la inserción entre importaciones del mismo modelo.
        Diccionarios.objects.select_for_update().only("pk").get(modelo=modelo.__name__)
        identificadores = crear_identificadores_en_lote(codigos)
        campos_importados = campos_disponibles - set(modelo.get_atributos_incoherentes())
        claves_importadas = campos_importados & campos_cultivo
        otros_campos = campos_importados - claves_importadas

        def filas_importadas():
            for linea in lineas:
                codigo = str(linea["identificador"]).strip()
                datos_modelo = {
                    campo: convertir_booleano_encuesta(linea[campo]) if campo in campos_booleanos else linea[campo]
                    for campo in otros_campos
                }
                datos_modelo.update({
                    campo: "0" if pd.isna(linea[campo]) else convertir_clave_cultivo(linea[campo])
                    for campo in claves_importadas
                })
                yield modelo(identificador=identificadores[codigo], anyo=year, **datos_modelo)

        insertar_filas_nuevas(modelo, filas_importadas(), year)

# La migración 0054 importa esta función para las opciones de su campo modo.
def get_all_filtros():
    from django.db.models import Lookup

    nombres = set()
    for modelo in apps.get_models():
        for campo in modelo._meta.get_fields():
            if not hasattr(campo, "get_lookups"):
                continue

            for nombre, clase in campo.get_lookups().items():
                if issubclass(clase, Lookup):
                    nombres.add(nombre)

    return [(nombre, nombre) for nombre in sorted(nombres)]

def get_all_models():
    from django.apps import apps
    modelos = list(apps.get_app_config('converter').get_models())
    modelos_a_excluir = ['Diccionarios', 'WatchFolder', 'Log', 'Estrato', 'Segmento', 'Canton', 'Parroquia', 'Identificador']
    return [m for m in modelos if m.__name__ not in modelos_a_excluir]

def get_atributos(modelo,app_label="converter"):
    try:
        ModeloRef = apps.get_model(app_label,modelo)
        return ModeloRef._meta.get_fields(),ModeloRef
    except LookupError:
        return "error"

def filtrar_modelo(modelo, filtros, *, para_calculo=False):
    from .campos_modelo import incluir_provincia, tiene_provincia_identificador
    operadores = {
        "=": "exact",
        "!=": "exact",
        ">": "gt",
        ">=": "gte",
        "<": "lt",
        "<=": "lte",
        "in range": "range",
        "contains": "icontains",
    }
    campos = [
        field.name
        for field in modelo._meta.concrete_fields
    ]
    if tiene_provincia_identificador(modelo):
        campos.append("provincia")
    query_set = incluir_provincia(modelo.objects.all())
    # recorro los atributos aplicando filtros si: 1º son atributos que deben mostrarse, 2º si tienen valor de filtro.
    atributos_relevantes = []
    for atributo, filtro in filtros.items():
        filtrar = filtro.get("filtrar")
        modo = filtro.get("modo")
        valor = filtro.get("valor")
        tipo = filtro.get("tipo")
        ### Si recibimos que no se filtran no se filtran entonces
        if not filtrar:
            continue
        if atributo not in campos:
            raise ValueError("Atributo no válido")

        ### Guardamos todos aquellos atributos que sean pedidos en la request
        atributos_relevantes.append(atributo)

        # En los cálculos cada agregado descarta solo los ausentes de su propio campo.
        if not para_calculo:
            if tipo in ["IntegerField", "FloatField", "DecimalField", "BigAutoField"]:
                query_set = query_set.exclude(**{f"{atributo}__in": [-1]})
            elif tipo not in ["BooleanField"]:
                query_set = query_set.exclude(**{f"{atributo}__in": ["-1", "-"]})

        if modo in ["in", "not in"]:
            from .models import Provincias
            if atributo != "provincia" or not tiene_provincia_identificador(modelo):
                raise ValueError("La selección múltiple solo está disponible para provincias")
            if not isinstance(valor, list) or not valor:
                raise ValueError("Selecciona al menos una provincia")
            if any(not isinstance(nombre, str) or nombre not in Provincias.labels for nombre in valor):
                raise ValueError("La selección contiene una provincia no válida")
            condicion = {"provincia__in": valor}
            query_set = query_set.exclude(**condicion) if modo == "not in" else query_set.filter(**condicion)
            continue
        if valor in [None, ""] or modo == "Todo":
            continue
        if atributo not in campos or modo not in operadores:
            raise ValueError(f"Atributo '{atributo}' u operador '{modo}' no válido")

        condicion = {
            f"{atributo}__{operadores[modo]}": (valor if operadores[modo] != "range" else [item.strip() for item in str(valor).split(",")])
        }
        if modo == "!=":
            query_set = query_set.exclude(**condicion)
        else:
            query_set = query_set.filter(**condicion)


    return query_set, atributos_relevantes

def paginar_resultados(querysets, paginas, limite):
    from django.core.paginator import Paginator
    from django.db.models import QuerySet
    resultados = {}

    for clave, datos in querysets.items():
        # Las listas (resultados de cálculos) ya vienen ordenadas
        if isinstance(datos, QuerySet):
            datos = datos.order_by("pk")

        paginador = Paginator(datos, limite)
        # get_page tolera valores inválidos o fuera de rango (devuelve la 1ª / última página)
        pagina_actual = paginador.get_page(paginas.get(clave, 1))

        resultados[clave] = {
            "datos": list(pagina_actual.object_list),
            "paginacion": {
                "pagina": pagina_actual.number,
                "limite": limite,
                "total": paginador.count,
                "total_paginas": paginador.num_pages,
                "tiene_anterior": pagina_actual.has_previous(),
                "tiene_siguiente": pagina_actual.has_next(),
            },
        }

    return resultados
