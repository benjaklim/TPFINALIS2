CORPORATE_DATA_FIELDS = [
    "id",
    "cp",
    "CUIT",
    "domicilio",
    "idreq",
    "idSeq",
    "localidad",
    "provincia",
    "sede",
    "seqID",
    "telefono",
    "web",
]

REQUEST_FIELDS = [
    "session",  # uuid4()
    "uuid",     # uuid.getnode()
    "action",   # "get" | "set" | "list" | "subscribe"
    "id",       # requerido en get/set
    "data",     # dict en set
]
