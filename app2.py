import json
import os
from bson import json_util
from pymongo import MongoClient
from pymongo.errors import PyMongoError


def cargar_env(ruta=".env"):
    """Lee el archivo .env usando solo Python nativo."""
    config = {}
    if not os.path.exists(ruta):
        raise FileNotFoundError(
            "No se encontró el archivo .env en la carpeta actual."
        )
    with open(ruta, "r", encoding="utf-8") as archivo:
        for linea in archivo:
            linea = linea.strip()
            if linea and not linea.startswith("#") and "=" in linea:
                clave, valor = linea.split("=", 1)
                config[clave.strip()] = valor.strip()
    return config


ENV = cargar_env()
MONGO_URI = ENV.get("MONGO_URI")
DB_NAME = ENV.get("DB_NAME", "activityleo_bigdata")
COL_NAME = ENV.get("COLLECTION_NAME", "propuestas_actividades")


def imprimir_evidencia(datos):
    """Imprime los resultados en formato JSON legible manejando ObjectId."""
    print("\n=================================================================")
    print(" EVIDENCIA DE EJECUCIÓN EN MONGODB ATLAS")
    print("=================================================================")
    print(json.dumps(datos, indent=2, ensure_ascii=False, default=json_util.default))
    print("=================================================================\n")


def conectar_coleccion():
    """Establece conexión directa con MongoDB Atlas y devuelve la colección."""
    if not MONGO_URI:
        raise ValueError("La variable MONGO_URI está vacía en el archivo .env")
    cliente = MongoClient(MONGO_URI)
    db = cliente[DB_NAME]
    return cliente, db[COL_NAME]


def menu():
    opciones = {
        "1": "Insertar UNA propuesta de actividad (insertOne)",
        "2": "Insertar VARIAS propuestas de ActivityLeo (insertMany)",
        "3": "Actualizar UNA propuesta de actividad (updateOne)",
        "4": "Actualizar VARIAS propuestas de una categoría (updateMany)",
        "5": "Buscar propuestas por UN atributo (categoría)",
        "6": "Buscar propuestas por VARIOS atributos (categoría + votos)",
        "7": "Buscar propuestas que NO tengan valores nulos en un atributo",
        "8": "Buscar propuestas que NO tengan un atributo en concreto",
        "9": "Buscar propuestas que coincidan con una lista de valores ($in)",
        "10": "Buscar propuestas con atributo numérico superior al valor ($gt)",
        "11": "Buscar propuestas que cumplan una condición u otra ($or)",
        "12": "Buscar propuestas que NO cumplan una condición ($not)",
        "13": "Eliminar UNA propuesta de actividad (deleteOne)",
        "14": "Eliminar VARIAS propuestas de una categoría (deleteMany)",
        "15": "Búsqueda ordenada de forma ASCENDENTE por votos",
        "16": "Búsqueda ordenada de forma DESCENDENTE por votos",
        "17": "Búsqueda limitada a 10 propuestas (.limit(10))",
        "18": "Filtrar propuestas por expresión regular ($regex)",
        "19": "Filtrar propuestas con operación de tipo Array ($all)",
        "20": "Filtrar propuestas con operación Evaluation distinta de regex ($mod)",
        "0": "Salir",
    }

    try:
        cliente, col = conectar_coleccion()
        # Verifica la conexión inicial
        cliente.admin.command("ping")
        print("\n[OK] Conectado exitosamente a MongoDB Atlas.")
    except Exception as e:
        print(f"\n[ERROR DE CONEXIÓN A ATLAS]: {e}")
        return

    while True:
        print("\n=================================================================")
        print(f" ACTIVITYLEO BIG DATA | BD: {DB_NAME} | Col: {COL_NAME}")
        print("=================================================================")
        for k, v in opciones.items():
            print(f" {k.rjust(2)} - {v}")

        opcion = input("\nSelecciona el número de operación a realizar: ").strip()

        if opcion == "0":
            print("Cerrando conexión y saliendo de ActivityLeo...")
            cliente.close()
            break

        try:
            # 1 - Insertar un registro
            if opcion == "1":
                titulo = input(
                    "Título de la propuesta (ej. Hackathon de Inteligencia Artificial): "
                )
                categoria = input(
                    "Categoría (ej. Tecnología y Robótica, Gaming y Esports, Deporte Urbano): "
                )
                espacio = input(
                    "Espacio asignado (ej. Aula de Informática 1, Salón de Actos): "
                )
                votos = int(input("Total de votos iniciales (ej. 18): "))
                capacidad = int(input("Capacidad máxima del espacio (ej. 30): "))
                doc = {
                    "titulo_propuesta": titulo,
                    "nombre_categoria": categoria,
                    "nombre_espacio": espacio,
                    "total_votos": votos,
                    "capacidad_maxima": capacidad,
                    "origen": "Encuesta Alumnos",
                    "estado": "Pendiente",
                    "etiquetas": ["eso", "bachillerato", "atlas"],
                    "observacion_comite": None,
                }
                total_antes = col.count_documents({})
                res = col.insert_one(doc)
                creado = col.find_one({"_id": res.inserted_id})
                total_despues = col.count_documents({})

                imprimir_evidencia({
                    "1_ESTADO_ACTUAL_ANTES": {"total_documentos_en_coleccion": total_antes},
                    "2_OPERACION_INSERT_ONE": {"id_generado": res.inserted_id, "registro_insertado": creado},
                    "3_VERIFICACION_DESPUES": {
                        "total_documentos_en_coleccion": total_despues,
                        "diferencia": f"+{total_despues - total_antes}",
                    },
                })

            # 2 - Insertar varios registros
            elif opcion == "2":
                docs = [
                    {
                        "id_propuesta": "PROP-01",
                        "titulo_propuesta": "Taller de Diseño e Impresión 3D",
                        "nombre_categoria": "Tecnología y Robótica",
                        "nombre_espacio": "Aula de Informática 1",
                        "total_votos": 50,
                        "capacidad_maxima": 25,
                        "horario_fijo": "2026-11-20 17:00:00",
                        "origen": "Encuesta Alumnos",
                        "estado": "Aprobada",
                        "etiquetas": ["3d", "tecnologia", "eso"],
                        "observacion_comite": "Aprobada por alta demanda de 2º y 3º ESO",
                    },
                    {
                        "id_propuesta": "PROP-02",
                        "titulo_propuesta": "Torneo Intercentros Gaming & Esports",
                        "nombre_categoria": "Gaming y Esports",
                        "nombre_espacio": "Salón de Actos",
                        "total_votos": 35,
                        "capacidad_maxima": 120,
                        "horario_fijo": "2026-11-21 18:00:00",
                        "origen": "Redes Sociales",
                        "estado": "Aprobada",
                        "etiquetas": ["gaming", "esports", "bachillerato"],
                        "observacion_comite": None,
                    },
                    {
                        "id_propuesta": "PROP-03",
                        "titulo_propuesta": "Liga de Baloncesto Urbano 3x3",
                        "nombre_categoria": "Deporte Urbano",
                        "nombre_espacio": "Pista Polideportiva Exterior",
                        "total_votos": 28,
                        "capacidad_maxima": 60,
                        "horario_fijo": "2026-11-22 11:00:00",
                        "origen": "Encuesta Alumnos",
                        "estado": "Confirmada",
                        "etiquetas": ["deporte", "baloncesto", "eso"],
                    },
                    {
                        "id_propuesta": "PROP-04",
                        "titulo_propuesta": "Club de Robótica Educativa Arduino",
                        "nombre_categoria": "Tecnología y Robótica",
                        "nombre_espacio": "Aula de Informática 1",
                        "total_votos": 42,
                        "capacidad_maxima": 30,
                        "horario_fijo": "2026-11-25 16:30:00",
                        "origen": "DynamoDB Tiempo Real",
                        "estado": "Aprobada",
                        "etiquetas": ["robotica", "tecnologia", "eso"],
                        "observacion_comite": "Prioridad zona Centro",
                    },
                    {
                        "id_propuesta": "PROP-05",
                        "titulo_propuesta": "Exhibición Skate y Parkour",
                        "nombre_categoria": "Deporte Urbano",
                        "nombre_espacio": "Pista Polideportiva Exterior",
                        "total_votos": 15,
                        "capacidad_maxima": 60,
                        "origen": "Redes Sociales",
                        "estado": "En revisión",
                        "etiquetas": ["deporte", "urbano"],
                    },
                ]
                total_antes = col.count_documents({})
                res = col.insert_many(docs)
                ids = res.inserted_ids
                creados = list(col.find({"_id": {"$in": ids}}))
                total_despues = col.count_documents({})

                imprimir_evidencia({
                    "1_ESTADO_ACTUAL_ANTES": {"total_documentos_en_coleccion": total_antes},
                    "2_OPERACION_INSERT_MANY": {"total_insertados": len(ids), "registros_creados": creados},
                    "3_VERIFICACION_DESPUES": {
                        "total_documentos_en_coleccion": total_despues,
                        "diferencia": f"+{total_despues - total_antes}",
                    },
                })

            # 3 - Actualizar un registro
            elif opcion == "3":
                titulo_buscar = input(
                    "Título exacto de la propuesta a actualizar (ej. Liga de Baloncesto Urbano 3x3): "
                )
                nuevos_votos = int(input("Nuevo total de votos registrados: "))

                antes = col.find_one({"titulo_propuesta": titulo_buscar})
                despues = col.find_one_and_update(
                    {"titulo_propuesta": titulo_buscar},
                    {"$set": {"total_votos": nuevos_votos, "estado": "Aprobada"}},
                    return_document=True,
                )

                imprimir_evidencia({
                    "1_ESTADO_ACTUAL_ANTES": antes,
                    "2_CAMBIO_APLICADO": {
                        "filtro": {"titulo_propuesta": titulo_buscar},
                        "nuevos_valores": {"total_votos": nuevos_votos, "estado": "Aprobada"},
                    },
                    "3_VERIFICACION_DESPUES": despues,
                })

            # 4 - Actualizar varios registros
            elif opcion == "4":
                cat = input(
                    "Categoría a actualizar masivamente (ej. Tecnología y Robótica o Deporte Urbano): "
                )
                votos_extra = int(
                    input("Cantidad de votos extra a sumar a esa categoría (ej. 10): ")
                )

                antes = list(col.find({"nombre_categoria": cat}))
                res = col.update_many(
                    {"nombre_categoria": cat},
                    {"$inc": {"total_votos": votos_extra}},
                )
                despues = list(col.find({"nombre_categoria": cat}))

                imprimir_evidencia({
                    "1_ESTADO_ACTUAL_ANTES": antes,
                    "2_OPERACION_UPDATE_MANY": {
                        "categoria_filtrada": cat,
                        "incremento_votos": votos_extra,
                        "documentos_modificados": res.modified_count,
                    },
                    "3_VERIFICACION_DESPUES": despues,
                })

            # 5 - Obtener varios registros por filtro de UN atributo
            elif opcion == "5":
                cat = input("Filtrar por nombre_categoria (ej. Tecnología y Robótica): ")
                total_col = col.count_documents({})
                encontrados = list(col.find({"nombre_categoria": cat}))

                imprimir_evidencia({
                    "1_CONTEXTO_COLECCION": {
                        "total_registros_en_bd": total_col,
                        "filtro_aplicado": {"nombre_categoria": cat},
                    },
                    "2_RESULTADOS_OBTENIDOS": {
                        "total_coincidencias": len(encontrados),
                        "registros": encontrados,
                    },
                })

            # 6 - Obtener varios registros por filtro de VARIOS atributos
            elif opcion == "6":
                cat = input("Categoría (ej. Tecnología y Robótica): ")
                votos_min = int(input("Votos mínimos requeridos (ej. 40): "))
                total_col = col.count_documents({})
                filtro = {"nombre_categoria": cat, "total_votos": {"$gte": votos_min}}
                encontrados = list(col.find(filtro))

                imprimir_evidencia({
                    "1_CONTEXTO_COLECCION": {
                        "total_registros_en_bd": total_col,
                        "filtro_compuesto": filtro,
                    },
                    "2_RESULTADOS_OBTENIDOS": {
                        "total_coincidencias": len(encontrados),
                        "registros": encontrados,
                    },
                })

            # 7 - Registros que NO tengan valores nulos en un atributo
            elif opcion == "7":
                atributo = (
                    input(
                        "Atributo a comprobar no nulo (Enter para 'observacion_comite'): "
                    ).strip()
                    or "observacion_comite"
                )
                todos = list(col.find({}, {"titulo_propuesta": 1, atributo: 1}))
                filtro = {atributo: {"$ne": None, "$exists": True}}
                filtrados = list(col.find(filtro))

                imprimir_evidencia({
                    "1_ESTADO_ACTUAL_TODOS_LOS_REGISTROS": todos,
                    "2_FILTRO_NO_NULOS": filtro,
                    "3_RESULTADOS_SIN_NULOS": {
                        "total_encontrados": len(filtrados),
                        "registros": filtrados,
                    },
                })

            # 8 - Registros que NO tengan un atributo en concreto
            elif opcion == "8":
                atributo = (
                    input(
                        "Atributo que NO debe existir (Enter para 'observacion_comite'): "
                    ).strip()
                    or "observacion_comite"
                )
                todos = list(col.find({}, {"titulo_propuesta": 1, atributo: 1}))
                filtro = {atributo: {"$exists": False}}
                filtrados = list(col.find(filtro))

                imprimir_evidencia({
                    "1_ESTADO_ACTUAL_TODOS_LOS_REGISTROS": todos,
                    "2_FILTRO_ATRIBUTO_INEXISTENTE": filtro,
                    "3_RESULTADOS_SIN_EL_ATRIBUTO": {
                        "total_encontrados": len(filtrados),
                        "registros": filtrados,
                    },
                })

            # 9 - Coincidencia con lista de valores ($in)
            elif opcion == "9":
                entrada = input(
                    "Categorías separadas por coma (ej. Gaming y Esports,Deporte Urbano): "
                )
                lista = [x.strip() for x in entrada.split(",") if x.strip()]
                total_col = col.count_documents({})
                encontrados = list(col.find({"nombre_categoria": {"$in": lista}}))

                imprimir_evidencia({
                    "1_CONTEXTO_COLECCION": {
                        "total_registros_en_bd": total_col,
                        "lista_buscada_in": lista,
                    },
                    "2_RESULTADOS_OBTENIDOS": {
                        "total_coincidencias": len(encontrados),
                        "registros": encontrados,
                    },
                })

            # 10 - Atributo numérico superior al especificado ($gt)
            elif opcion == "10":
                valor = int(
                    input("Mostrar propuestas con total_votos SUPERIOR a (ej. 30): ")
                )
                todos_resumen = list(col.find({}, {"titulo_propuesta": 1, "total_votos": 1}))
                encontrados = list(col.find({"total_votos": {"$gt": valor}}))

                imprimir_evidencia({
                    "1_ESTADO_ACTUAL_VOTOS": todos_resumen,
                    "2_FILTRO_NUMERICO": {"total_votos": {"$gt": valor}},
                    "3_RESULTADOS_SUPERIORES": {
                        "total_coincidencias": len(encontrados),
                        "registros": encontrados,
                    },
                })

            # 11 - Una condición u otra ($or)
            elif opcion == "11":
                espacio = input("Condición 1 - Espacio igual a (ej. Salón de Actos): ")
                votos = int(input("Condición 2 - O total_votos mayor a (ej. 45): "))
                filtro = {
                    "$or": [
                        {"nombre_espacio": espacio},
                        {"total_votos": {"$gt": votos}},
                    ]
                }
                encontrados = list(col.find(filtro))

                imprimir_evidencia({
                    "1_FILTRO_OR_APLICADO": filtro,
                    "2_RESULTADOS_OBTENIDOS": {
                        "total_coincidencias": len(encontrados),
                        "registros": encontrados,
                    },
                })

            # 12 - No cumplan una condición en concreto ($not)
            elif opcion == "12":
                cap = int(
                    input("Excluir propuestas cuya capacidad_maxima sea mayor a (ej. 50): ")
                )
                todos_resumen = list(
                    col.find({}, {"titulo_propuesta": 1, "capacidad_maxima": 1})
                )
                filtro = {"capacidad_maxima": {"$not": {"$gt": cap}}}
                encontrados = list(col.find(filtro))

                imprimir_evidencia({
                    "1_ESTADO_ACTUAL_CAPACIDADES": todos_resumen,
                    "2_FILTRO_NEGACION_NOT": filtro,
                    "3_RESULTADOS_QUE_NO_SUPERAN_LIMITE": {
                        "total_encontrados": len(encontrados),
                        "registros": encontrados,
                    },
                })

            # 13 - Eliminar un registro
            elif opcion == "13":
                titulo = input(
                    "Título exacto de la propuesta a eliminar (ej. Exhibición Skate y Parkour): "
                )
                total_antes = col.count_documents({})
                eliminado = col.find_one_and_delete({"titulo_propuesta": titulo})
                total_despues = col.count_documents({})

                imprimir_evidencia({
                    "1_ESTADO_ACTUAL_ANTES": {"total_documentos_en_coleccion": total_antes},
                    "2_REGISTRO_ELIMINADO": eliminado,
                    "3_VERIFICACION_DESPUES": {
                        "total_documentos_en_coleccion": total_despues,
                        "sigue_existiendo": col.find_one({"titulo_propuesta": titulo}),
                    },
                })

            # 14 - Eliminar varios registros
            elif opcion == "14":
                cat = input(
                    "Eliminar todas las propuestas de la categoría (ej. Deporte Urbano): "
                )
                total_antes = col.count_documents({})
                a_borrar = list(col.find({"nombre_categoria": cat}))
                res = col.delete_many({"nombre_categoria": cat})
                total_despues = col.count_documents({})

                imprimir_evidencia({
                    "1_ESTADO_ACTUAL_ANTES": {
                        "total_documentos_en_coleccion": total_antes,
                        "documentos_que_coinciden": a_borrar,
                    },
                    "2_OPERACION_DELETE_MANY": {"total_eliminados": res.deleted_count},
                    "3_VERIFICACION_DESPUES": {
                        "total_documentos_en_coleccion": total_despues,
                        "restantes_de_esa_categoria": list(col.find({"nombre_categoria": cat})),
                    },
                })

            # 15 - Búsqueda ordenada ASCENDENTE
            elif opcion == "15":
                campo = (
                    input(
                        "Campo para ordenar ascendente (Enter para 'total_votos'): "
                    ).strip()
                    or "total_votos"
                )
                ordenados = list(col.find().sort(campo, 1))

                imprimir_evidencia({
                    "1_CRITERIO_ORDENACION": {"campo": campo, "direccion": "ASCENDENTE (1)"},
                    "2_RESULTADOS_ORDENADOS": ordenados,
                })

            # 16 - Búsqueda ordenada DESCENDENTE
            elif opcion == "16":
                campo = (
                    input(
                        "Campo para ordenar descendente (Enter para 'total_votos'): "
                    ).strip()
                    or "total_votos"
                )
                ordenados = list(col.find().sort(campo, -1))

                imprimir_evidencia({
                    "1_CRITERIO_ORDENACION": {"campo": campo, "direccion": "DESCENDENTE (-1)"},
                    "2_RESULTADOS_ORDENADOS": ordenados,
                })

            # 17 - Búsqueda limitada a 10 registros
            elif opcion == "17":
                total_en_coleccion = col.count_documents({})
                limitados = list(col.find().limit(10))

                imprimir_evidencia({
                    "1_ESTADO_ACTUAL_COLECCION": {
                        "total_documentos_disponibles": total_en_coleccion,
                        "limite_aplicado": 10,
                    },
                    "2_RESULTADOS_DEVUELTOS": {
                        "total_mostrados": len(limitados),
                        "registros": limitados,
                    },
                })

            # 18 - Expresión regular ($regex)
            elif opcion == "18":
                patron = input(
                    "Patrón regex en 'titulo_propuesta' (ej. ^Taller|Torneo): "
                )
                todos_titulos = list(col.find({}, {"titulo_propuesta": 1}))
                encontrados = list(
                    col.find({"titulo_propuesta": {"$regex": patron, "$options": "i"}})
                )

                imprimir_evidencia({
                    "1_TITULOS_EXISTENTES": todos_titulos,
                    "2_EXPRESION_REGULAR": {
                        "patron": patron,
                        "opciones": "i (insensible a mayúsculas)",
                    },
                    "3_RESULTADOS_COINCIDENTES": {
                        "total": len(encontrados),
                        "registros": encontrados,
                    },
                })

            # 19 - Operación de tipo Array ($all)
            elif opcion == "19":
                entrada = input(
                    "Etiquetas que deben estar TODAS en el array (ej. tecnologia,eso): "
                )
                tags = [x.strip() for x in entrada.split(",") if x.strip()]
                todos_arrays = list(col.find({}, {"titulo_propuesta": 1, "etiquetas": 1}))
                encontrados = list(col.find({"etiquetas": {"$all": tags}}))

                imprimir_evidencia({
                    "1_ARRAYS_ACTUALES_EN_BD": todos_arrays,
                    "2_OPERADOR_ARRAY_ALL": {"etiquetas_requeridas": tags},
                    "3_RESULTADOS_COINCIDENTES": {
                        "total": len(encontrados),
                        "registros": encontrados,
                    },
                })

            # 20 - Operación de tipo Evaluation distinta de regex ($mod)
            elif opcion == "20":
                divisor = int(
                    input(
                        "Buscar propuestas cuya 'capacidad_maxima' sea múltiplo de (ej. 10): "
                    )
                )
                todas_capacidades = list(
                    col.find({}, {"titulo_propuesta": 1, "capacidad_maxima": 1})
                )
                encontrados = list(col.find({"capacidad_maxima": {"$mod": [divisor, 0]}}))

                imprimir_evidencia({
                    "1_CAPACIDADES_ACTUALES_EN_BD": todas_capacidades,
                    "2_OPERADOR_EVALUATION_MOD": {
                        "campo": "capacidad_maxima",
                        "divisor": divisor,
                        "residuo_esperado": 0,
                    },
                    "3_RESULTADOS_COINCIDENTES": {
                        "total": len(encontrados),
                        "registros": encontrados,
                    },
                })

            else:
                print("Opción no válida. Intenta de nuevo.")

        except ValueError:
            print("\n[ERROR DE ENTRADA]: Debes ingresar un número entero válido.")
        except PyMongoError as e:
            print(f"\n[ERROR DE MONGODB]: {e}")


if __name__ == "__main__":
    menu()
