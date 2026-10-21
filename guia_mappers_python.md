# Instrucciones para implementar los mappers en Python

## Alcance

Los DTO y las entidades ya están implementados. Inspecciónalos y utiliza sus campos, tipos, nombres e imports reales. Implementa únicamente los mappers: no crees ni modifiques DTO, entidades, servicios, repositorios ni herramientas MCP.

Los mappers convierten DTO de entrada en entidades y entidades en DTO de salida. No realizan consultas, validaciones de existencia, generación de IDs, guardado ni conversión a documentos MongoDB. No agregues `to_document` ni `from_document`.

## 1. Identificar y organizar los mappers

Crea un archivo por mapper, siguiendo las carpetas existentes. Para cada entidad, identifica su DTO de entrada, su DTO de salida y los objetos o listas anidados que necesitan conversión.

Usa los nombres `toEntity`, `toResponseDTO` y `toResponseDTOList` exactamente como aparecen aquí. Implementa métodos estáticos, con parámetros y retornos tipados. Los ejemplos siguientes son plantillas: adapta nombres y atributos a los modelos existentes.

Si hay varios DTO de entrada o salida para una misma entidad, utiliza mappers separados por operación o representación para conservar estos nombres. No declares varias implementaciones del mismo método cambiando solo el tipo del parámetro: en Python la última definición sobrescribiría las anteriores.

## 2. Método toEntity

Convierte un DTO de entrada en una entidad mediante asignación explícita de campos.

```python
class TrayectoMapper:

    @staticmethod
    def toEntity(dto: TrayectoEntradaDTO) -> Trayecto:
        return Trayecto(
            orden=dto.orden,
            estacion_origen_id=dto.estacion_origen_id,
            estacion_destino_id=dto.estacion_destino_id,
            distancia_km=dto.distancia_km,
        )
```

Reglas:

- Copia los campos permitidos por el DTO hacia los atributos correspondientes de la entidad.
- Respeta la forma en que la entidad representa un ID todavía no generado. No generes IDs en el mapper ni los pidas al cliente.
- Conserva los IDs de relaciones existentes.
- No consultes repositorios para resolver relaciones.
- Cuando necesites datos originales para construir un resumen, recíbelos como argumentos adicionales, ya consultados y validados por el servicio.
- Para objetos embebidos nuevos, delega en el `toEntity` del mapper correspondiente.

Ejemplo dentro del `toEntity` de una ruta:

```python
return Ruta(
    id=None,
    nombre=dto.nombre,
    trayectos=[
        TrayectoMapper.toEntity(trayecto_dto)
        for trayecto_dto in dto.trayectos
    ],
)
```

Este ejemplo supone que la entidad existente permite `id=None` antes de guardar. Si utiliza otra convención, respétala sin modificarla.

## 3. Método toResponseDTO

Convierte una entidad en su DTO de salida. Incluye exclusivamente los campos definidos en el DTO existente.

Ejemplo dentro de `TrayectoMapper`:

```python
@staticmethod
def toResponseDTO(trayecto: Trayecto) -> TrayectoSalidaDTO:
    return TrayectoSalidaDTO(
        orden=trayecto.orden,
        estacion_origen_id=trayecto.estacion_origen_id,
        estacion_destino_id=trayecto.estacion_destino_id,
        distancia_km=trayecto.distancia_km,
    )
```

Para un objeto anidado, utiliza la conversión individual de su mapper. Para una lista anidada, utiliza `toResponseDTOList` de su mapper.

No vuelvas a consultar los originales para preparar un resumen: convierte los datos que contiene la entidad recibida. Si la operación requiere información adicional, el servicio debe obtenerla antes de llamar al mapper.

## 4. Método toResponseDTOList

Convierte una lista de entidades en una lista de DTO de salida reutilizando siempre `toResponseDTO`.

```python
@staticmethod
def toResponseDTOList(
    trayectos: list[Trayecto],
) -> list[TrayectoSalidaDTO]:
    return [
        TrayectoMapper.toResponseDTO(trayecto)
        for trayecto in trayectos
    ]
```

Es el equivalente en Python de:

```java
return trayectos.stream()
    .map(this::toResponseDTO)
    .toList();
```

Reglas:

- No dupliques el mapeo de campos dentro del método de lista.
- Conserva el orden de la lista recibida.
- Una lista vacía debe devolver `[]`.
- No conviertas silenciosamente `None` en una lista vacía si el contrato exige una lista.
- Este método sirve tanto para resultados de listados como para listas embebidas dentro de otra entidad.

## 5. Componer mappers: estación con lista de torniquetes

El mapper de torniquetes convierte cada elemento y proporciona el método de lista. El mapper de estación delega en él.

Si la estación contiene resúmenes de torniquetes, el mapper debe recibir ese tipo de resumen, no exigir atributos que solo existen en el torniquete completo.

```python
class TorniqueteResumenMapper:

    @staticmethod
    def toResponseDTO(
        resumen: TorniqueteResumen,
    ) -> TorniqueteResumenSalidaDTO:
        return TorniqueteResumenSalidaDTO(
            torniquete_id=resumen.torniquete_id,
            marca=resumen.marca,
            estado=resumen.estado,
        )

    @staticmethod
    def toResponseDTOList(
        resumenes: list[TorniqueteResumen],
    ) -> list[TorniqueteResumenSalidaDTO]:
        return [
            TorniqueteResumenMapper.toResponseDTO(resumen)
            for resumen in resumenes
        ]
```

El mapper de estación llama al método de lista:

```python
class EstacionMapper:

    @staticmethod
    def toResponseDTO(estacion: Estacion) -> EstacionSalidaDTO:
        if estacion.id is None:
            raise ValueError("La estación todavía no tiene ID")

        return EstacionSalidaDTO(
            id=estacion.id,
            nombre=estacion.nombre,
            torniquetes=TorniqueteResumenMapper.toResponseDTOList(
                estacion.torniquetes
            ),
        )

    @staticmethod
    def toResponseDTOList(
        estaciones: list[Estacion],
    ) -> list[EstacionSalidaDTO]:
        return [
            EstacionMapper.toResponseDTO(estacion)
            for estacion in estaciones
        ]
```

La comprobación del ID solo detecta que se está intentando construir una salida que requiere ID desde una entidad todavía no persistida; no es una consulta ni una validación de negocio.

Si el DTO de salida existente se llama `TorniqueteSalidaDTO` y tiene los campos requeridos, utiliza ese DTO. Si los modelos existentes usan `TorniqueteMapper` en lugar de un mapper separado de resumen, adapta el nombre. No crees nuevos DTO ni fuerces el uso de un DTO completo cuando los resúmenes no contienen todos sus campos.

## 6. Construir resúmenes desde relaciones ya resueltas

Para construir una estación desde IDs de torniquetes existentes, `toEntity` puede recibir la lista de originales que el servicio ya obtuvo. El mapper no resuelve los IDs por sí mismo.

Un método auxiliar reutilizable puede construir el resumen:

```python
# Dentro de TorniqueteResumenMapper
@staticmethod
def toResumen(torniquete: Torniquete) -> TorniqueteResumen:
    return TorniqueteResumen(
        torniquete_id=torniquete.id,
        marca=torniquete.marca,
        estado=torniquete.estado,
    )
```

El `toEntity` de estación lo utiliza:

```python
# Dentro de EstacionMapper
@staticmethod
def toEntity(
    dto: EstacionEntradaDTO,
    torniquetes: list[Torniquete],
) -> Estacion:
    return Estacion(
        id=None,
        nombre=dto.nombre,
        torniquetes=[
            TorniqueteResumenMapper.toResumen(torniquete)
            for torniquete in torniquetes
        ],
    )
```

El servicio es responsable de entregar todos los torniquetes correctos, validados y en el orden esperado. El mapper únicamente transforma esa lista.

No implementes un `toEntity` artificial para un resumen que no tiene DTO de entrada. En ese caso, utiliza el auxiliar `toResumen` y los dos métodos de salida. Si el objeto embebido sí tiene un DTO de entrada existente, implementa sus tres métodos.

## 7. Resumen de métodos que deben implementarse

| Caso existente | Métodos |
| --- | --- |
| Entidad con DTO de entrada y salida | `toEntity`, `toResponseDTO`, `toResponseDTOList` |
| Objeto embebido nuevo con DTO de entrada y salida | Los mismos tres métodos |
| Resumen construido internamente, con DTO solo de salida | `toResponseDTO`, `toResponseDTOList` y, cuando sea necesario, auxiliar `toResumen` |

## 8. Revisión final del agente

1. Verifica que los imports apunten a los DTO y entidades existentes.
2. Comprueba que cada campo se mapee explícitamente con el tipo correcto.
3. Comprueba que cada lista reutilice la conversión individual.
4. Comprueba que el mapper principal llame al mapper del objeto anidado.
5. Comprueba que no se confundan entidades completas con resúmenes.
6. Comprueba que no haya acceso a BD, generación de IDs, reglas de negocio ni conversiones BSON.
7. Entrega únicamente los archivos de mappers implementados y señala cualquier incompatibilidad detectada en los modelos existentes, sin modificarlos por iniciativa propia.
