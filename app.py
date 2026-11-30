import json
import os
import subprocess


def cargar_env(ruta=".env"):
    """Lee el archivo .env usando solo Python nativo (sin librerías externas)."""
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
COL = ENV.get("COLLECTION_NAME", "propuestas_actividades")


def ejecutar_mongo(js_code):
    """Ejecuta operaciones de MongoDB en AWS a través del contenedor puente."""
    script_completo = f"""
    const dbRef = db.getSiblingDB('{DB_NAME}');
    const col = dbRef.getCollection('{COL}');
    {js_code}
    """
    comando = [
        "docker",
        "exec",
        "-i",
        "aws_mongo_bridge",
        "mongosh",
        MONGO_URI,
        "--quiet",
        "--eval",
        script_completo,
    ]
    resultado = subprocess.run(comando, capture_output=True, text=True)
    if resultado.returncode != 0:
        print("\n[ERROR DE CONEXIÓN]:", resultado.stderr)
    else:
        salida = resultado.stdout.strip()
        print("\n--- RESPUESTA DESDE MONGODB (ACTIVITYLEO - AWS) ---")
        print(
            salida
            if salida
            else "Operación ejecutada (0 documentos devueltos)."
        )
        print("---------------------------------------------------\n")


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
        "10": (
            "Buscar propuestas con atributo numérico superior al valor ($gt)"
        ),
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

    while True:
        print("\n=================================================================")
        print(f" ACTIVITYLEO BIG DATA | BD: {DB_NAME} | Col: {COL}")
        print("=================================================================")
        for k, v in opciones.items():
            print(f" {k.rjust(2)} - {v}")

        opcion = input("\nSelecciona el número de operación a realizar: ").strip()

        if opcion == "0":
            print("Saliendo de ActivityLeo...")
            break

        # 1 - Insertar un registro
        elif opcion == "1":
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
                "etiquetas": ["eso", "bachillerato", "aws"],
                "observacion_comite": None,  # Valor nulo intencionado para probar punto 7
            }
            js = f"""
            const res = col.insertOne({json.dumps(doc)});
            printjson({{
                operacion: "insertOne",
                id_creado: res.insertedId,
                propuesta_creada: col.findOne({{_id: res.insertedId}})
            }});
            """
            ejecutar_mongo(js)

        # 2 - Insertar varios registros (Datos reales extraídos de activityleo_datos_unificados.json)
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
                    "observacion_comite": None,  # Nulo para el punto 7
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
                    # Sin 'observacion_comite' para probar el punto 8 ($exists: false)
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
                    # Sin 'observacion_comite' para el punto 8
                },
            ]
            js = f"""
            const res = col.insertMany({json.dumps(docs)});
            const ids = Object.values(res.insertedIds);
            printjson({{
                operacion: "insertMany",
                total_insertados: ids.length,
                propuestas_creadas: col.find({{_id: {{$in: ids}}}}).toArray()
            }});
            """
            ejecutar_mongo(js)

        # 3 - Actualizar un registro
        elif opcion == "3":
            titulo_buscar = input(
                "Título exacto de la propuesta a actualizar (ej. Liga de Baloncesto Urbano 3x3): "
            )
            nuevos_votos = int(input("Nuevo total de votos registrados: "))
            js = f"""
            const actualizado = col.findOneAndUpdate(
                {{titulo_propuesta: {json.dumps(titulo_buscar)}}},
                {{$set: {{total_votos: {nuevos_votos}, estado: "Aprobada"}}}},
                {{returnDocument: "after"}}
            );
            printjson({{operacion: "updateOne", propuesta_actualizada: actualizado}});
            """
            ejecutar_mongo(js)

        # 4 - Actualizar varios registros
        elif opcion == "4":
            cat = input(
                "Categoría a actualizar masivamente (ej. Tecnología y Robótica): "
            )
            votos_extra = int(
                input("Cantidad de votos extra a sumar a esa categoría (ej. 10): ")
            )
            js = f"""
            const res = col.updateMany(
                {{nombre_categoria: {json.dumps(cat)}}},
                {{$inc: {{total_votos: {votos_extra}}}}}
            );
            printjson({{
                operacion: "updateMany",
                total_modificados: res.modifiedCount,
                propuestas_actualizadas: col.find({{nombre_categoria: {json.dumps(cat)}}}).toArray()
            }});
            """
            ejecutar_mongo(js)

        # 5 - Obtener varios registros por filtro de UN atributo
        elif opcion == "5":
            cat = input(
                "Filtrar por nombre_categoria (ej. Tecnología y Robótica): "
            )
            js = f"""
            printjson(col.find({{nombre_categoria: {json.dumps(cat)}}}).toArray());
            """
            ejecutar_mongo(js)

        # 6 - Obtener varios registros por filtro de VARIOS atributos
        elif opcion == "6":
            cat = input("Categoría (ej. Tecnología y Robótica): ")
            votos_min = int(input("Votos mínimos requeridos (ej. 40): "))
            js = f"""
            printjson(col.find({{nombre_categoria: {json.dumps(cat)}, total_votos: {{$gte: {votos_min}}}}}).toArray());
            """
            ejecutar_mongo(js)

        # 7 - Registros que NO tengan valores nulos en un atributo
        elif opcion == "7":
            atributo = (
                input(
                    "Atributo a comprobar no nulo (Enter para 'observacion_comite'): "
                ).strip()
                or "observacion_comite"
            )
            js = f"""
            printjson(col.find({{{json.dumps(atributo)}: {{$ne: null, $exists: true}}}}).toArray());
            """
            ejecutar_mongo(js)

        # 8 - Registros que NO tengan un atributo en concreto
        elif opcion == "8":
            atributo = (
                input(
                    "Atributo que NO debe existir en el documento (Enter para 'observacion_comite'): "
                ).strip()
                or "observacion_comite"
            )
            js = f"""
            printjson(col.find({{{json.dumps(atributo)}: {{$exists: false}}}}).toArray());
            """
            ejecutar_mongo(js)

        # 9 - Coincidencia con lista de valores ($in)
        elif opcion == "9":
            entrada = input(
                "Categorías separadas por coma (ej. Gaming y Esports,Deporte Urbano): "
            )
            lista = [x.strip() for x in entrada.split(",") if x.strip()]
            js = f"""
            printjson(col.find({{nombre_categoria: {{$in: {json.dumps(lista)}}}}}).toArray());
            """
            ejecutar_mongo(js)

        # 10 - Atributo numérico superior al especificado ($gt)
        elif opcion == "10":
            valor = int(
                input("Mostrar propuestas con total_votos SUPERIOR a (ej. 30): ")
            )
            js = f"""
            printjson(col.find({{total_votos: {{$gt: {valor}}}}}).toArray());
            """
            ejecutar_mongo(js)

        # 11 - Una condición u otra ($or)
        elif opcion == "11":
            espacio = input(
                "Condición 1 - Espacio igual a (ej. Salón de Actos): "
            )
            votos = int(
                input("Condición 2 - O total_votos mayor a (ej. 45): ")
            )
            js = f"""
            printjson(col.find({{$or: [{{nombre_espacio: {json.dumps(espacio)}}}, {{total_votos: {{$gt: {votos}}}}}]}}).toArray());
            """
            ejecutar_mongo(js)

        # 12 - No cumplan una condición en concreto ($not)
        elif opcion == "12":
            cap = int(
                input(
                    "Excluir propuestas cuya capacidad_maxima sea mayor a (ej. 50): "
                )
            )
            js = f"""
            printjson(col.find({{capacidad_maxima: {{$not: {{$gt: {cap}}}}}}}).toArray());
            """
            ejecutar_mongo(js)

        # 13 - Eliminar un registro
        elif opcion == "13":
            titulo = input(
                "Título exacto de la propuesta a eliminar (ej. Exhibición Skate y Parkour): "
            )
            js = f"""
            const eliminado = col.findOneAndDelete({{titulo_propuesta: {json.dumps(titulo)}}});
            printjson({{operacion: "deleteOne", propuesta_eliminada: eliminado}});
            """
            ejecutar_mongo(js)

        # 14 - Eliminar varios registros
        elif opcion == "14":
            cat = input(
                "Eliminar todas las propuestas de la categoría (ej. Deporte Urbano): "
            )
            js = f"""
            const a_borrar = col.find({{nombre_categoria: {json.dumps(cat)}}}).toArray();
            const res = col.deleteMany({{nombre_categoria: {json.dumps(cat)}}});
            printjson({{
                operacion: "deleteMany",
                total_eliminados: res.deletedCount,
                propuestas_eliminadas: a_borrar
            }});
            """
            ejecutar_mongo(js)

        # 15 - Búsqueda ordenada ASCENDENTE
        elif opcion == "15":
            campo = (
                input(
                    "Campo para ordenar ascendente (Enter para 'total_votos'): "
                ).strip()
                or "total_votos"
            )
            js = f"""
            printjson(col.find().sort({{{json.dumps(campo)}: 1}}).toArray());
            """
            ejecutar_mongo(js)

        # 16 - Búsqueda ordenada DESCENDENTE
        elif opcion == "16":
            campo = (
                input(
                    "Campo para ordenar descendente (Enter para 'total_votos'): "
                ).strip()
                or "total_votos"
            )
            js = f"""
            printjson(col.find().sort({{{json.dumps(campo)}: -1}}).toArray());
            """
            ejecutar_mongo(js)

        # 17 - Búsqueda limitada a 10 registros
        elif opcion == "17":
            js = """
            printjson(col.find().limit(10).toArray());
            """
            ejecutar_mongo(js)

        # 18 - Expresión regular ($regex)
        elif opcion == "18":
            patron = input(
                "Patrón regex en 'titulo_propuesta' (ej. ^Taller|Torneo): "
            )
            js = f"""
            printjson(col.find({{titulo_propuesta: {{$regex: {json.dumps(patron)}, $options: "i"}}}}).toArray());
            """
            ejecutar_mongo(js)

        # 19 - Operación de tipo Array ($all)
        elif opcion == "19":
            entrada = input(
                "Etiquetas que deben estar TODAS en el array (ej. tecnologia,eso): "
            )
            tags = [x.strip() for x in entrada.split(",") if x.strip()]
            js = f"""
            printjson(col.find({{etiquetas: {{$all: {json.dumps(tags)}}}}}).toArray());
            """
            ejecutar_mongo(js)

        # 20 - Operación de tipo Evaluation distinta de regex ($mod)
        elif opcion == "20":
            divisor = int(
                input(
                    "Buscar propuestas cuya 'capacidad_maxima' sea múltiplo de (ej. 10): "
                )
            )
            js = f"""
            printjson(col.find({{capacidad_maxima: {{$mod: [{divisor}, 0]}}}}).toArray());
            """
            ejecutar_mongo(js)

        else:
            print("Opción no válida. Intenta de nuevo.")


if __name__ == "__main__":
    menu()