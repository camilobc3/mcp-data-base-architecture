from __future__ import annotations

import os
from collections.abc import Mapping
from datetime import date, datetime, timezone
from typing import Any, Literal

from pymongo import MongoClient

from .entity_document import from_document
from .mongo_repository import MongoRepository
from models.entity.reporte_cu17.recarga_estacion_reporte_entity import (
    RecargaEstacionReporteEntity,
)
from models.entity.reporte_cu17.turno_ruta_vehiculo_reporte_entity import (
    TurnoRutaVehiculoReporteEntity,
)
from models.entity.reporte_cu17.uso_estacion_reporte_entity import (
    UsoEstacionReporteEntity,
)


def build_cu17_refresh_pipeline(
    *,
    summary_collection: str,
    recharge_collection: str,
    shift_collection: str,
    station_collection: str,
    route_collection: str,
    vehicle_collection: str,
) -> list[dict[str, Any]]:
    usage_pipeline: list[dict[str, Any]] = [
        {"$match": {"fecha_hora": {"$type": "date"}}},
        {
            "$lookup": {
                "from": station_collection,
                "localField": "torniquete.estacion_id",
                "foreignField": "_id",
                "as": "_estacion",
            }
        },
        {"$unwind": {"path": "$_estacion", "preserveNullAndEmptyArrays": True}},
        {
            "$group": {
                "_id": {
                    "fecha": {
                        "$dateToString": {"format": "%Y-%m-%d", "date": "$fecha_hora"}
                    },
                    "estacion_id": "$torniquete.estacion_id",
                },
                "nombre_estacion": {
                    "$first": {
                        "$ifNull": ["$_estacion.nombre", "$torniquete.nombre_estacion"]
                    }
                },
                "cantidad_usos": {"$sum": 1},
                "monto_descontado_total": {"$sum": "$monto_descontado"},
            }
        },
        {
            "$project": {
                "_id": {
                    "seccion": {"$literal": "usos_por_estacion"},
                    "fecha": "$_id.fecha",
                    "estacion_id": "$_id.estacion_id",
                },
                "seccion": {"$literal": "usos_por_estacion"},
                "fecha": "$_id.fecha",
                "estacion_id": "$_id.estacion_id",
                "nombre_estacion": 1,
                "cantidad_usos": 1,
                "monto_descontado_total": 1,
            }
        },
    ]
    recharge_pipeline: list[dict[str, Any]] = [
        {"$match": {"fecha_hora": {"$type": "date"}}},
        {
            "$lookup": {
                "from": station_collection,
                "localField": "estacion.estacion_id",
                "foreignField": "_id",
                "as": "_estacion",
            }
        },
        {"$unwind": {"path": "$_estacion", "preserveNullAndEmptyArrays": True}},
        {
            "$group": {
                "_id": {
                    "fecha": {
                        "$dateToString": {"format": "%Y-%m-%d", "date": "$fecha_hora"}
                    },
                    "estacion_id": "$estacion.estacion_id",
                },
                "nombre_estacion": {
                    "$first": {"$ifNull": ["$_estacion.nombre", "$estacion.nombre"]}
                },
                "cantidad_recargas": {"$sum": 1},
                "monto_recargado_total": {"$sum": "$monto"},
            }
        },
        {
            "$project": {
                "_id": {
                    "seccion": {"$literal": "recargas_por_estacion"},
                    "fecha": "$_id.fecha",
                    "estacion_id": "$_id.estacion_id",
                },
                "seccion": {"$literal": "recargas_por_estacion"},
                "fecha": "$_id.fecha",
                "estacion_id": "$_id.estacion_id",
                "nombre_estacion": 1,
                "cantidad_recargas": 1,
                "monto_recargado_total": 1,
            }
        },
    ]
    shift_pipeline: list[dict[str, Any]] = [
        {"$match": {"fechahorainicio": {"$type": "date"}}},
        {
            "$lookup": {
                "from": route_collection,
                "localField": "ruta.ruta_id",
                "foreignField": "_id",
                "as": "_ruta",
            }
        },
        {"$unwind": {"path": "$_ruta", "preserveNullAndEmptyArrays": True}},
        {
            "$lookup": {
                "from": vehicle_collection,
                "localField": "vehiculo.vehiculo_id",
                "foreignField": "_id",
                "as": "_vehiculo",
            }
        },
        {"$unwind": {"path": "$_vehiculo", "preserveNullAndEmptyArrays": True}},
        {
            "$group": {
                "_id": {
                    "fecha": {
                        "$dateToString": {
                            "format": "%Y-%m-%d",
                            "date": "$fechahorainicio",
                        }
                    },
                    "ruta_id": "$ruta.ruta_id",
                    "vehiculo_id": "$vehiculo.vehiculo_id",
                },
                "nombre_ruta": {
                    "$first": {"$ifNull": ["$_ruta.nombre", "$ruta.nombre_ruta"]}
                },
                "placa_o_identificador": {
                    "$first": {
                        "$ifNull": [
                            "$_vehiculo.placa_o_identificador",
                            "$vehiculo.placa_o_identificador",
                        ]
                    }
                },
                "tipo_vehiculo": {
                    "$first": {
                        "$ifNull": ["$_vehiculo.tipo_vehiculo", "$vehiculo.tipo_vehiculo"]
                    }
                },
                "cantidad_turnos": {"$sum": 1},
            }
        },
        {
            "$project": {
                "_id": {
                    "seccion": {"$literal": "turnos_por_ruta_vehiculo"},
                    "fecha": "$_id.fecha",
                    "ruta_id": "$_id.ruta_id",
                    "vehiculo_id": "$_id.vehiculo_id",
                },
                "seccion": {"$literal": "turnos_por_ruta_vehiculo"},
                "fecha": "$_id.fecha",
                "ruta_id": "$_id.ruta_id",
                "nombre_ruta": 1,
                "vehiculo_id": "$_id.vehiculo_id",
                "placa_o_identificador": 1,
                "tipo_vehiculo": 1,
                "cantidad_turnos": 1,
            }
        },
    ]
    return [
        *usage_pipeline,
        {"$unionWith": {"coll": recharge_collection, "pipeline": recharge_pipeline}},
        {"$unionWith": {"coll": shift_collection, "pipeline": shift_pipeline}},
        {"$out": summary_collection},
    ]


def build_cu17_report_pipeline(
    *,
    start_date: date,
    end_date: date,
    granularity: Literal["diario", "mensual"],
    limit: int,
) -> list[dict[str, Any]]:
    sections = (
        "usos_por_estacion",
        "recargas_por_estacion",
        "turnos_por_ruta_vehiculo",
    )
    return [
        {
            "$match": {
                "seccion": {"$in": list(sections)},
                "fecha": {"$gte": start_date.isoformat(), "$lte": end_date.isoformat()},
            }
        },
        {
            "$facet": {
                section: _build_report_section_pipeline(
                    section=section,
                    granularity=granularity,
                    limit=limit,
                )
                for section in sections
            }
        },
    ]


def _build_report_section_pipeline(
    *,
    section: str,
    granularity: Literal["diario", "mensual"],
    limit: int,
) -> list[dict[str, Any]]:
    period = "$fecha" if granularity == "diario" else {"$substrBytes": ["$fecha", 0, 7]}
    group_id: dict[str, Any] = {"periodo": period}
    project: dict[str, Any] = {"_id": 0, "periodo": "$_id.periodo"}
    sort: dict[str, int] = {"periodo": 1}

    if section in {"usos_por_estacion", "recargas_por_estacion"}:
        group_id["estacion_id"] = "$estacion_id"
        project.update({"estacion_id": "$_id.estacion_id", "nombre_estacion": 1})
        sort["estacion_id"] = 1
        metric_fields = (
            ("cantidad_usos", "monto_descontado_total")
            if section == "usos_por_estacion"
            else ("cantidad_recargas", "monto_recargado_total")
        )
    elif section == "turnos_por_ruta_vehiculo":
        group_id.update({"ruta_id": "$ruta_id", "vehiculo_id": "$vehiculo_id"})
        project.update({
            "ruta_id": "$_id.ruta_id",
            "nombre_ruta": 1,
            "vehiculo_id": "$_id.vehiculo_id",
            "placa_o_identificador": 1,
            "tipo_vehiculo": 1,
        })
        sort.update({"ruta_id": 1, "vehiculo_id": 1})
        metric_fields = ("cantidad_turnos",)
    else:
        raise ValueError(f"Sección de reporte CU-17 no permitida: {section}")

    group: dict[str, Any] = {"_id": group_id}
    for field in metric_fields:
        group[field] = {"$sum": f"${field}"}
        project[field] = 1

    for field in ("nombre_estacion", "nombre_ruta", "placa_o_identificador", "tipo_vehiculo"):
        if field in project:
            group[field] = {"$first": f"${field}"}

    return [
        {"$match": {"seccion": section}},
        {"$group": group},
        {"$project": project},
        {"$sort": sort},
        {"$limit": limit},
    ]


class ReporteCU17Repository(MongoRepository):
    def __init__(
        self,
        database_name: str | None = None,
        mongo_uri: str | None = None,
        client: MongoClient[Any] | None = None,
    ) -> None:
        super().__init__(
            collection_name=os.getenv("MONGO_CU17_SUMMARY_COLLECTION", "resumen_cu17"),
            database_name=database_name,
            mongo_uri=mongo_uri,
            client=client,
        )

    def refrescar_resumen(self) -> int:
        database = self.collection.database
        summary_name = self.collection.name
        usage_name = os.getenv("MONGO_USO_TARJETA_COLLECTION", "uso_tarjeta")
        recharge_name = os.getenv("MONGO_RECARGAS_COLLECTION", "recargas")
        shift_name = os.getenv("MONGO_TURNOS_COLLECTION", "turnos")
        station_name = os.getenv("MONGO_ESTACIONES_COLLECTION", "estaciones")
        route_name = os.getenv("MONGO_RUTAS_COLLECTION", "rutas")
        vehicle_name = os.getenv("MONGO_VEHICULOS_COLLECTION", "vehiculos")
        source_names = {
            usage_name,
            recharge_name,
            shift_name,
            station_name,
            route_name,
            vehicle_name,
        }
        if len(source_names) != 6:
            raise ValueError("Las colecciones fuente del reporte CU-17 deben ser distintas")
        if summary_name in source_names:
            raise ValueError(
                "La colección de resumen CU-17 no puede coincidir con una colección fuente"
            )

        pipeline = build_cu17_refresh_pipeline(
            summary_collection=summary_name,
            recharge_collection=recharge_name,
            shift_collection=shift_name,
            station_collection=station_name,
            route_collection=route_name,
            vehicle_collection=vehicle_name,
        )
        timeout = int(os.getenv("MONGO_CU17_REFRESH_TIMEOUT_MS", "300000"))
        with database[usage_name].aggregate(
            pipeline,
            maxTimeMS=timeout,
            allowDiskUse=True,
        ) as cursor:
            list(cursor)

        self.collection.create_index(
            [("seccion", 1), ("fecha", 1)],
            name="cu17_seccion_fecha",
        )
        self.collection.replace_one(
            {"_id": "_metadata"},
            {"_id": "_metadata", "actualizado_en": datetime.now(timezone.utc)},
            upsert=True,
        )
        return self.collection.count_documents({"_id": {"$ne": "_metadata"}})

    def obtener_actualizacion(self) -> datetime | None:
        metadata = self.collection.find_one({"_id": "_metadata"}, {"actualizado_en": 1})
        if metadata is None:
            return None
        updated_at = metadata.get("actualizado_en")
        return updated_at if isinstance(updated_at, datetime) else None

    def leer_reporte(
        self,
        start_date: date,
        end_date: date,
        granularity: Literal["diario", "mensual"],
        limit: int,
    ) -> tuple[
        list[UsoEstacionReporteEntity],
        list[RecargaEstacionReporteEntity],
        list[TurnoRutaVehiculoReporteEntity],
    ]:
        pipeline = build_cu17_report_pipeline(
            start_date=start_date,
            end_date=end_date,
            granularity=granularity,
            limit=limit,
        )
        result = list(
            self.collection.aggregate(
                pipeline,
                maxTimeMS=int(os.getenv("MONGO_QUERY_TIMEOUT_MS", "5000")),
                allowDiskUse=False,
            )
        )
        sections: Mapping[str, list[Mapping[str, Any]]]
        sections = result[0] if result else {}
        return (
            [
                from_document(UsoEstacionReporteEntity, document)
                for document in sections.get("usos_por_estacion", [])
            ],
            [
                from_document(RecargaEstacionReporteEntity, document)
                for document in sections.get("recargas_por_estacion", [])
            ],
            [
                from_document(TurnoRutaVehiculoReporteEntity, document)
                for document in sections.get("turnos_por_ruta_vehiculo", [])
            ],
        )
