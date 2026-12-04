from time import perf_counter

from business.generador_consulta import GeneradorConsulta
from business.consulta_registro_service import ConsultaRegistroService
from data.repository import Repository
from models.dto.consulta_dinamica_entrada_dto import ConsultaDinamicaEntradaDTO
from models.dto.consulta_dinamica_salida_dto import ConsultaDinamicaSalidaDTO


class ConsultaDinamicaService:
    # Contexto estatico TOON, verificado contra las entidades y sus componentes.
    # Los nombres de tipos siguientes describen objetos embebidos, no colecciones.
    DATABASE_TOON: str = """colecciones[17]{nombre,tipo}:
  usuarios,Usuario
  vendedores,Vendedor
  conductores,Conductor
  mecanicos,Mecanico
  estaciones,Estacion
  vehiculos,Vehiculo
  rutas,Ruta
  tarjetas,Tarjeta
  recargas,Recarga
  uso_tarjeta,UsoTarjeta
  turnos,Turno
  mantenimientos,Mantenimiento
  consultas,Consulta
  documentos_originales,DocumentoOriginal
  chunks_documentos,DocumentoChunk
  imagenes,Imagen
  evaluaciones,Evaluacion
tipos:
  Usuario:
    _id: int
    tipo_documento: str
    documento: str
    nombre: str
    email: str
    telefono: str
    fecha_registro: datetime
  Vendedor:
    _id: int
    nombre: str
    tipo_documento: str
    documento: str
    email: str
    telefono: str
  Conductor:
    _id: int
    nombre: str
    licencia: str
    tipo_documento: str
    documento: str
    email: str
    telefono: str
  Mecanico:
    _id: int
    nombre: str
    especialidad: str
    tipo_documento: str
    documento: str
    email: str
    telefono: str
  Estacion:
    _id: int
    nombre: str
    direccion: str
    ubicacion: Ubicacion
    tiene_accesibilidad: bool
    estado: str
    torniquetes: Torniquete[]
  Vehiculo:
    _id: int
    placa_o_identificador: str
    modelo: str
    marca: str
    a_fabricacion: int
    capacidad_max: int
    estado: str
    tipo_vehiculo: str
    detalles_especificos: Bus | Metro | Cable
  Ruta:
    _id: int
    nombre: str
    modalidad: str
    descripcion: str
    estado: str
    distancia_km: float
    horarios: Horario[]
    trayectos: Trayecto[]
    tarifas: Tarifa[]
  Tarjeta:
    _id: int
    usuario: UsuarioResumen
    tipo_usuario: str
    saldo: float
    fecha_emision: datetime
    fecha_vencimiento: datetime
    estado: str
  Recarga:
    _id: int
    tarjeta: TarjetaResumen
    vendedor: VendedorResumen
    fecha_hora: datetime
    monto: float
    forma_pago: str
    estacion: EstacionResumen
  UsoTarjeta:
    _id: int
    tarjeta: TarjetaResumen
    fecha_hora: datetime
    monto_descontado: float
    saldo_resultante: float
    torniquete: TorniqueteResumen
  Turno:
    _id: int
    fechahorainicio: datetime
    fechahorafin: datetime
    tipo: str
    conductor: ConductorResumen
    vehiculo: VehiculoResumen
    ruta: RutaResumen
  Mantenimiento:
    _id: int
    vehiculo: VehiculoResumen
    mecanico: MecanicoResumen
    fecha: datetime
    tipo_mantenimiento: str
    descripcion: str
    costo_total: float
    estado: str
    proximo_mantenimiento: datetime
    repuestos: Repuesto[]
  Consulta:
    _id: int
    tipo_consulta: str
    texto_pregunta: str | null
    imagen_origen: str | null
    fecha: datetime
    filtros: ConsultaFiltros
    caso_prueba: CasoPrueba | null
    ejecuciones: Ejecucion[]
    origen: str
    herramienta: str | null
    parametros: object | null
    consulta_generada: str | null
    total_resultados: int | null
    duracion_ms: int | null
    estado: str
  DocumentoOriginal:
    _id: int
    doc_id: str
    titulo: str
    tipo_documento: str
    modalidad: str
    version: str
    fecha_publicacion: datetime
    url_fuente: str
    contenido_completo: str
  DocumentoChunk:
    _id: int
    chunk_id: str
    doc_id: str
    orden_chunk: int
    titulo_seccion: str
    tipo_documento: str
    modalidad: str
    estrategia_chunking: str
    modelo_embedding: str
    tipo_dano_relacionado: str | null
    vehiculo_id: int | null
    estacion_id: int | null
    contenido_chunk: str
    embedding: float[]
  Imagen:
    _id: int
    codigo_imagen: str
    titulo: str
    descripcion: str
    url_storage: str
    mime_type: str
    etiquetas: str[]
    embedding_imagen: float[]
    embedding_texto: float[]
    metadata: ImagenMetadata
  Evaluacion:
    _id: int
    consulta_id: int
    estrategia_chunking: str | null
    fecha: datetime
    tipo_busqueda: str
    run_id: str | null
    resultados: (ResultadoTexto | ResultadoImagen)[]
    respuesta_generada: str | null
    evidencia_suficiente: bool | null
    modelo_respuesta: str | null
    metricas: Metricas | null
    avg_text_score: float | null
    avg_image_score: float | null
    score_global: float | null
    modelo_eval: str | null
  Ubicacion:
    latitud: float
    longitud: float
  Torniquete:
    torniquete_id: int
    marca: str
    estado: str
  Bus:
    placa: str
    combustible: str
  Metro:
    numero_vagones: int
    capacidad_vagon: int
  Cable:
    numero_cabina: int
    peso_max_kg: float
  Horario:
    horario_id: int
    tipo_dia: str
    primer_servicio: str
    ultimo_servicio: str
    hora_pico_inicio: str
    hora_pico_fin: str
  Trayecto:
    orden: int
    estacion_id: int
    nombre_estacion: str
    distancia_cumulada: float
    es_terminal: bool
  Tarifa:
    tipo_usuario: str
    valor: float
    valor_integracion: float
    vigencia_desde: datetime
    vigencia_hasta: datetime
  UsuarioResumen:
    usuario_id: int
    nombre: str
  VendedorResumen:
    vendedor_id: int
    nombre: str
  ConductorResumen:
    conductor_id: int
    nombre: str
    licencia: str
  MecanicoResumen:
    mecanico_id: int
    nombre: str
    especialidad: str
  EstacionResumen:
    estacion_id: int
    nombre: str
  VehiculoResumen:
    vehiculo_id: int
    placa_o_identificador: str
    tipo_vehiculo: str
  RutaResumen:
    ruta_id: int
    nombre_ruta: str
  TarjetaResumen:
    tarjeta_id: int
    tipo_usuario: str
  TorniqueteResumen:
    torniquete_id: int
    estacion_id: int
    nombre_estacion: str
  Repuesto:
    repuesto_id: int
    nombre: str
    cantidad: int
    costo_unitario: float
  ConsultaFiltros:
    tipo_vehiculo: str | null
    modalidad: str | null
    tipo_documento: str | null
  CasoPrueba:
    codigo: str
    ground_truth: str | null
    caso_uso: str | null
    involucra: str[]
    criterio_evaluacion: str | null
    comportamiento_esperado: str | null
  Ejecucion:
    estrategia_chunking: str
    top_k_text: int
    top_k_images: int
    respuesta_generada: str
    resultados: (ResultadoTexto | ResultadoImagen)[]
  ResultadoTexto:
    tipo_resultado: TEXTO
    ranking: int
    score_similitud: float
    chunk_ref: ChunkRef
    contenido_chunk: str
    score_vectorial: float | null
    posicion_vectorial: int | null
    score_textual: float | null
    posicion_textual: int | null
    score_hibrido: float | null
  ResultadoImagen:
    tipo_resultado: IMAGEN
    ranking: int
    score_similitud: float
    imagen_ref: ImagenRef
    descripcion: str
  ChunkRef:
    documento_id: int
    doc_id: str
    chunk_id: str
  ImagenRef:
    imagen_id: int
    codigo_imagen: str
  ImagenMetadata:
    modalidad: str
    tipo_dano: str
    vehiculo_id: int | null
    mantenimiento_id: int | null
    estacion_id: int | null
  Metricas:
    faithfulness: float
    answer_relevancy: float
    context_recall: float
notas:
  identificadores: IDs raiz enteros BSON de 64 bits; fechas BSON UTC.
  relaciones: Snapshots; no se actualizan automaticamente.
  estacion_uso: UsoTarjeta no tiene estacion_id raiz; esta en torniquete.estacion_id.
  componentes: Tarifas y torniquetes no son colecciones raiz.
  variantes: Vehiculo.tipo_vehiculo selecciona BUS o METRO o CABLE_AEREO.
"""

    def __init__(
        self,
        generador: GeneradorConsulta,
        repository: Repository,
        consulta_registro: ConsultaRegistroService | None = None,
    ) -> None:
        self.generador = generador
        self.repository = repository
        self.consulta_registro = consulta_registro

    def consultar(
        self,
        dto: ConsultaDinamicaEntradaDTO,
        *,
        herramienta: str = "consulta_dinamica",
    ) -> ConsultaDinamicaSalidaDTO:
        inicio = perf_counter()
        consulta: str | None = None
        try:
            consulta = self.generador.generar(dto.consulta, self.DATABASE_TOON)
            # Todas las tools dinamicas devuelven como maximo 100 documentos.
            resultados = self.repository.query(consulta, limit=100, dinamica=True)
        except Exception:
            if self.consulta_registro is not None:
                self.consulta_registro.registrar(
                    tipo_consulta="MONGO_DINAMICA",
                    herramienta=herramienta,
                    texto_pregunta=dto.consulta,
                    parametros={"consulta": dto.consulta},
                    consulta_generada=consulta,
                    duracion_ms=round((perf_counter() - inicio) * 1000),
                    estado="FALLIDA",
                )
            raise

        if self.consulta_registro is not None:
            self.consulta_registro.registrar(
                tipo_consulta="MONGO_DINAMICA",
                herramienta=herramienta,
                texto_pregunta=dto.consulta,
                parametros={"consulta": dto.consulta},
                consulta_generada=consulta,
                total_resultados=len(resultados),
                duracion_ms=round((perf_counter() - inicio) * 1000),
            )
        return ConsultaDinamicaSalidaDTO(resultados=resultados, total=len(resultados))
