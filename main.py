import random
import requests
from pydantic import BaseModel
from typing import List, Optional
from fastapi import FastAPI, HTTPException, status, Header
import os
import json

app = FastAPI(title="PokéDex API de David Romero")

ARCHIVO_DB = "pokedex.json"

# Definimos la contraseña secreta
CLAVE_SECRETA = "Skibiditoilet"


# Estructura de datos base (Se usará si el archivo JSON no existe inicialmente)
pokedex_base = {
    1: {
        "nombre": "Bulbasaur", "tipo": ["Plapnta", "Veneno"], "nivel": 5, "habilidad": ["Espesura"], "generacion": 1,
        "movimientos": ["Placaje", "Gruñido", "Drenadoras", "Látigo Cepa"],
        "estadisticas": {"hp": 45, "ataque": 49, "defensa": 49, "ataque_especial": 65, "defensa_especial": 65, "velocidad": 45}
    },
    2: {
        "nombre": "Ivysaur", "tipo": ["Planta", "Veneno"], "nivel": 16, "habilidad": ["Espesura"], "generacion": 1,
        "movimientos": ["Hoja Afilada", "Polvo Veneno", "Derribo", "Látigo Cepa"],
        "estadisticas": {"hp": 60, "ataque": 62, "defensa": 63, "ataque_especial": 80, "defensa_especial": 80, "velocidad": 60}
    },
    3: {
        "nombre": "Venusaur", "tipo": ["Planta", "Veneno"], "nivel": 32, "habilidad": ["Espesura"], "generacion": 1,
        "movimientos": ["Rayo Solar", "Bomba Lodo", "Terremoto", "Abatidoras"],
        "estadisticas": {"hp": 80, "ataque": 82, "defensa": 83, "ataque_especial": 100, "defensa_especial": 100, "velocidad": 80}
    },
    4: {
        "nombre": "Charmander", "tipo": ["Fuego"], "nivel": 5, "habilidad": ["Mar Llamas"], "generacion": 1,
        "movimientos": ["Arañazo", "Gruñido", "Ascuas", "Pantalla de Humo"],
        "estadisticas": {"hp": 39, "ataque": 52, "defensa": 43, "ataque_especial": 60, "defensa_especial": 50, "velocidad": 65}
    },
    5: {
        "nombre": "Charmeleon", "tipo": ["Fuego"], "nivel": 16, "habilidad": ["Mar Llamas"], "generacion": 1,
        "movimientos": ["Furia Dragón", "Colmillo Ígneo", "Pirotecnia", "Cuchillada"],
        "estadisticas": {"hp": 58, "ataque": 64, "defensa": 58, "ataque_especial": 80, "defensa_especial": 65, "velocidad": 80}
    },
    6: {
        "nombre": "Charizard", "tipo": ["Fuego", "Volador"], "nivel": 36, "habilidad": ["Mar Llamas"], "generacion": 1,
        "movimientos": ["Lanzallamas", "Tajo Aéreo", "Envite Ígneo", "Garra Dragón"],
        "estadisticas": {"hp": 78, "ataque": 84, "defensa": 78, "ataque_especial": 109, "defensa_especial": 85, "velocidad": 100}
    },
    7: {
        "nombre": "Squirtle", "tipo": ["Agua"], "nivel": 5, "habilidad": ["Torrente"], "generacion": 1,
        "movimientos": ["Placaje", "Látigo", "Pistola Agua", "Refugio"],
        "estadisticas": {"hp": 44, "ataque": 48, "defensa": 65, "ataque_especial": 50, "defensa_especial": 64, "velocidad": 43}
    },
    8: {
        "nombre": "Wartortle", "tipo": ["Agua"], "nivel": 16, "habilidad": ["Torrente"], "generacion": 1,
        "movimientos": ["Giro Rápido", "Mordisco", "Hidropulso", "Protección"],
        "estadisticas": {"hp": 59, "ataque": 63, "defensa": 80, "ataque_especial": 65, "defensa_especial": 80, "velocidad": 58}
    },
    9: {
        "nombre": "Blastoise", "tipo": ["Agua"], "nivel": 36, "habilidad": ["Torrente"], "generacion": 1,
        "movimientos": ["Hidrobomba", "Defensa Férrea", "Cabezazo", "Rayo Hielo"],
        "estadisticas": {"hp": 79, "ataque": 83, "defensa": 100, "ataque_especial": 85, "defensa_especial": 105, "velocidad": 78}
    },
    778: {
        "nombre": "Mimikyu", "tipo": ["Fantasma", "Hada"], "nivel": 50, "habilidad": ["Disfraz"], "generacion": 7,
        "movimientos": ["Sombra Vil", "Carantoña", "Danza Espada", "Garra Umbría"],
        "estadisticas": {"hp": 55, "ataque": 90, "defensa": 80, "ataque_especial": 50, "defensa_especial": 105, "velocidad": 96}
    }
}

def cargar_pokedex() -> dict:
    """ Devuelve la Pokedex completa desde el archivo JSON """
    if not os.path.exists(ARCHIVO_DB):
        guardar_pokedex(pokedex_base)
        return pokedex_base

    with open(ARCHIVO_DB, "r", encoding="utf-8") as f:
        datos_texto = json.load(f)
        return {int(k): v for k, v in datos_texto.items()}

def guardar_pokedex(pokedex_actualizada: dict):
    """ Guarda los cambios de la Pokedex en el disco duro """
    with open(ARCHIVO_DB, "w", encoding="utf-8") as f:
        json.dump(pokedex_actualizada, f, ensure_ascii=False, indent=4)

# Sub-modelo de Pydantic para mantener las estadísticas ordenadas
class Estadisticas(BaseModel):
    hp: int
    ataque: int
    defensa: int
    ataque_especial: int
    defensa_especial: int
    velocidad: int

# Modelo principal actualizado
class Pokemon(BaseModel):
    id: int
    nombre: str
    tipo: List[str]
    nivel: int
    habilidad: List[str]
    generacion: int
    movimientos: List[str]
    estadisticas: Estadisticas

# Sub-modelo parcial para actualizaciones parciales
class EstadisticasParcial(BaseModel):
    hp: int | None = None
    ataque: int | None = None
    defensa: int | None = None
    ataque_especial: int | None = None
    defensa_especial: int | None = None
    velocidad: int | None = None

class PokemonParcial(BaseModel):
    id: int | None = None
    nombre: str | None = None
    tipo: List[str] | None = None
    nivel: int | None = None
    habilidad: List[str] | None = None
    generacion: int | None = None
    movimientos: List[str] | None = None
    estadisticas: EstadisticasParcial | None = None

@app.get("/")
def leer_raiz():
    return {"mensaje": "¡Bienvenido a la PokéDex API con Estadísticas y Persistencia!"}

@app.get("/pokemons")
def obtener_todos_los_pokemon(tipo: str = None, habilidad: str = None, movimiento: str = None):
    pokedex_local = cargar_pokedex()

    if tipo is None and habilidad is None and movimiento is None:
        return pokedex_local

    resultados = pokedex_local

    # 1. Validación y Filtro de Tipo
    if tipo:
        tipo_existe = any(tipo.capitalize() in p["tipo"] for p in pokedex_local.values())
        if not tipo_existe:
            raise HTTPException(
                status_code=404,
                detail=f"No existe ningún Pokémon de tipo {tipo.capitalize()} en la PokéDex..."
            )
        resultados = {id: p for id, p in resultados.items() if tipo.capitalize() in p["tipo"]}

    # 2. Validación y Filtro de Habilidad
    if habilidad:
        hab_existe = any(any(habilidad.lower() == h.lower() for h in p["habilidad"]) for p in pokedex_local.values())
        if not hab_existe:
            raise HTTPException(
                status_code=404,
                detail=f"No existe ningún Pokémon con la habilidad '{habilidad}' en la PokéDex..."
            )
        resultados = {id: p for id, p in resultados.items() if any(habilidad.lower() == h.lower() for h in p["habilidad"])}

    # 3. Validación y Filtro de Movimiento
    if movimiento:
        mov_existe = any(any(movimiento.title() == m.title() for m in p["movimientos"]) for p in pokedex_local.values())
        if not mov_existe:
            raise HTTPException(
                status_code=404,
                detail=f"No existe ningún Pokémon con el movimiento '{movimiento}' en la PokéDex..."
            )
        resultados = {id: p for id, p in resultados.items() if any(movimiento.title() == m.title() for m in p["movimientos"])}

    # 4. Verificación de combinaciones imposibles
    if not resultados:
        mensaje_error = "No se encontraron Pokémon"
        if tipo:
            mensaje_error += f" de tipo {tipo.capitalize()}"
        if habilidad:
            mensaje_error += f" con la habilidad '{habilidad}'"
        if movimiento:
            mensaje_error += f" con el movimiento '{movimiento}'"
        raise HTTPException(
            status_code=404,
            detail=f"{mensaje_error} en la PokéDex..."
        )

    return resultados

# Endpoint Alternativo para Frontend (Paginación)
@app.get("/pokemons/catalogo")
def obtener_catalogo_paginado(page: int = 1, size: int = 3):
    if page <= 0 or size <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Los valores de página (page) y tamaño (size) deben ser números enteros mayores a cero."
        )

    pokedex_local = cargar_pokedex()
    items_totales = list(pokedex_local.items())

    indice_inicio = (page - 1) * size
    indice_fin = indice_inicio + size
    items_rebanados = items_totales[indice_inicio:indice_fin]
    resultado_diccionario = dict(items_rebanados)

    return {
        "pagina_actual": page,
        "tamano_pagina": size,
        "resultado": resultado_diccionario
    }

@app.get("/pokemons/{pokemon_id}")
def obtener_por_id(pokemon_id: int):
    pokedex_local = cargar_pokedex()
    if pokemon_id not in pokedex_local:
        raise HTTPException(status_code=404, detail=f"Aún no has registrado el pokemon número {pokemon_id}")
    return pokedex_local[pokemon_id]


# Endpoint para Registrar un nuevo pokemon
@app.post("/pokemons", status_code=status.HTTP_201_CREATED)
def registrar_nuevo_pokemon(nuevo_pokemon: Pokemon, x_api_key: Optional[str] = Header(None)):
    if x_api_key != CLAVE_SECRETA:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="¡No puedes atrapar pokemon de otros entrenadores!"
        )

    pokedex_local = cargar_pokedex()
    nuevo_id = nuevo_pokemon.id

    if nuevo_id in pokedex_local:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"¡Ya existe un pokemon con el ID #{nuevo_id}! Se trata de {pokedex_local[nuevo_id]['nombre']}"
        )

    pokedex_local[nuevo_id] = nuevo_pokemon.model_dump(exclude={"id"})
    guardar_pokedex(pokedex_local)

    return {
        "mensaje": f"¡Ya está! {nuevo_pokemon.nombre} ha sido añadido a la pokedex con el ID: {nuevo_id}",
        "datos": pokedex_local[nuevo_id]
    }


# Endpoint para Actualización Completa (Protegido con API Key)
@app.put("/pokemons/{pokemon_id}")
def actualizar_pokemon_completo(pokemon_id: int, pokemon_actualizado: Pokemon, x_api_key: Optional[str] = Header(None)):
    if x_api_key != CLAVE_SECRETA:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="¡Acceso denegado! No tienes permiso para modificar este Pokémon."
        )

    pokedex_local = cargar_pokedex()
    if pokemon_id not in pokedex_local:
        raise HTTPException(
            status_code=404,
            detail=f"No se puede actualizar. ¡El Pokémon con el ID# {pokemon_id} no existe en la región!"
        )

    pokedex_local[pokemon_id] = pokemon_actualizado.model_dump(exclude={"id"})
    guardar_pokedex(pokedex_local)

    return {
        "mensaje": f"¡Éxito! El Pokémon con el ID #{pokemon_id} ha sido actualizado correctamente.",
        "datos": pokedex_local[pokemon_id]
    }


# Endpoint para Actualización Parcial (Protegido con API Key)
@app.patch("/pokemons/{pokemon_id}")
def actualizar_pokemon_parcial(pokemon_id: int, pokemon_actualizado: PokemonParcial, x_api_key: Optional[str] = Header(None)):
    if x_api_key != CLAVE_SECRETA:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="¡Acceso denegado! No tienes permiso para modificar este Pokémon."
        )

    pokedex_local = cargar_pokedex()
    if pokemon_id not in pokedex_local:
        raise HTTPException(
            status_code=404,
            detail=f"No se puede actualizar parcialmente. ¡El Pokémon con el ID# {pokemon_id} no existe en la región!"
        )

    datos_almacenados = pokedex_local[pokemon_id]
    datos_nuevos = pokemon_actualizado.model_dump(exclude_unset=True)

    if "estadisticas" in datos_nuevos and datos_nuevos["estadisticas"] is not None:
        estadisticas_combinadas = {**datos_almacenados["estadisticas"], **datos_nuevos["estadisticas"]}
        datos_nuevos["estadisticas"] = estadisticas_combinadas

    modelo_almacenado = Pokemon(id=pokemon_id, **datos_almacenados)
    pokemon_final = modelo_almacenado.model_copy(update=datos_nuevos)
    pokedex_local[pokemon_id] = pokemon_final.model_dump(exclude={"id"})

    # Guardar los cambios de inmediato en el disco duro
    guardar_pokedex(pokedex_local)

    return {
        "mensaje": f"El Pokémon con el ID #{pokemon_id} fue actualizado parcialmente con éxito.",
        "datos": pokedex_local[pokemon_id]
    }


# Endpoint para Eliminar un pokemon (Protegido con API Key)
@app.delete("/pokemons/{pokemon_id}")
def eliminar_pokemon(pokemon_id: int, x_api_key: Optional[str] = Header(None)):
    if x_api_key != CLAVE_SECRETA:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="¡Acceso denegado! No tienes permiso para eliminar este Pokémon."
        )

    pokedex_local = cargar_pokedex()

    if pokemon_id not in pokedex_local:
        raise HTTPException(
            status_code=404,
            detail=f"No se puede eliminar. ¡El Pokémon con el ID #{pokemon_id} no existe en la región!"
        )

    pokemon_eliminado = pokedex_local.pop(pokemon_id)

    # Guardar los cambios de inmediato en el disco duro
    guardar_pokedex(pokedex_local)

    return {
        "mensaje": f"El Pokémon '{pokemon_eliminado['nombre']}' (ID #{pokemon_id}) fue eliminado permanentemente de la PokéDex.",
        "datos_eliminados": pokemon_eliminado
    }

# Endpoint para obtener información de internet (expandido - Unidad 3)
@app.get("/investigar/{nombre}", response_model=Pokemon, response_model_exclude={"generacion"})
def investigar_pokemon_externo(nombre: str):
    url_externa = f"https://pokeapi.co/api/v2/pokemon/{nombre.lower()}"
    respuesta = requests.get(url_externa)

    if respuesta.status_code != status.HTTP_200_OK:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No hay información de {nombre.capitalize()} en la PokeAPI externa"
        )

    datos = respuesta.json()

    tipos = [t["type"]["name"].capitalize() for t in datos["types"]]
    habilidad = [datos["abilities"][0]["ability"]["name"]]
    movimientos = [m["move"]["name"] for m in datos["moves"][:4]]

    hp_base = datos["stats"][0]["base_stat"]
    ataque_base = datos["stats"][1]["base_stat"]
    defensa_base = datos["stats"][2]["base_stat"]
    ataque_especial_base = datos["stats"][3]["base_stat"]
    defensa_especial_base = datos["stats"][4]["base_stat"]
    velocidad_base = datos["stats"][5]["base_stat"]

    estadisticas = Estadisticas(
        hp=hp_base,
        ataque=ataque_base,
        defensa=defensa_base,
        ataque_especial=ataque_especial_base,
        defensa_especial=defensa_especial_base,
        velocidad=velocidad_base
    )

    pokemon_externo = Pokemon(
        id=datos["id"],
        nombre=datos["name"],
        tipo=tipos,
        nivel=random.randint(1, 100),
        habilidad=habilidad,
        generacion=0,
        movimientos=movimientos,
        estadisticas=estadisticas
    )

    return pokemon_externo