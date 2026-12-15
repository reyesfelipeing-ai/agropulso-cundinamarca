from config_nube import supabase

USUARIOS_SISTEMA = {
    "admin@reyxa.co": {
        "password": "agropulso2026",
        "nombre_completo": "Ing. Felipe Reyes (Admin)",
        "email": "admin@reyxa.co",
        "rol": "ADMIN",
        "estacion_asignada": None,
        "finca_nombre": "Red Departamental Cundinamarca",
    },
    "coordinacion@agropulso.org": {
        "password": "agropulso2026",
        "nombre_completo": "Coordinación Agro Pulso",
        "email": "coordinacion@agropulso.org",
        "rol": "ADMIN",
        "estacion_asignada": None,
        "finca_nombre": "Red Departamental Cundinamarca",
    },
    "sopo": {
        "password": "sopo2026",
        "nombre_completo": "Encargado Finca Sopó",
        "email": "finca.sopo@agropulso.org",
        "rol": "FINCA",
        "estacion_asignada": "UDVTA-SOP-16",
        "finca_nombre": "Finca Piloto Sopó",
    },
    "finca.sopo@agropulso.org": {
        "password": "sopo2026",
        "nombre_completo": "Encargado Finca Sopó",
        "email": "finca.sopo@agropulso.org",
        "rol": "FINCA",
        "estacion_asignada": "UDVTA-SOP-16",
        "finca_nombre": "Finca Piloto Sopó",
    },
    "ubate": {
        "password": "ubate2026",
        "nombre_completo": "Encargado Finca Ubaté",
        "email": "finca.ubate@agropulso.org",
        "rol": "FINCA",
        "estacion_asignada": "UDVTA-UBA-12",
        "finca_nombre": "Finca Piloto Ubaté",
    },
    "finca.ubate@agropulso.org": {
        "password": "ubate2026",
        "nombre_completo": "Encargado Finca Ubaté",
        "email": "finca.ubate@agropulso.org",
        "rol": "FINCA",
        "estacion_asignada": "UDVTA-UBA-12",
        "finca_nombre": "Finca Piloto Ubaté",
    },
}


def iniciar_sesion(usuario: str, password: str):
    clave = (usuario or "").strip().lower()
    pwd = (password or "").strip()

    if clave in USUARIOS_SISTEMA and USUARIOS_SISTEMA[clave]["password"] == pwd:
        perfil = USUARIOS_SISTEMA[clave].copy()
        perfil.pop("password", None)
        return perfil

    try:
        res = (
            supabase.table("usuarios")
            .select("*")
            .eq("email", clave)
            .eq("password", pwd)
            .limit(1)
            .execute()
        )
        if res.data:
            u = res.data[0]
            return {
                "nombre_completo": u.get("nombre_completo", clave),
                "email": u.get("email", clave),
                "rol": u.get("rol", "FINCA"),
                "estacion_asignada": u.get("estacion_asignada"),
                "finca_nombre": u.get("finca_nombre", "Predio Monitoreado"),
            }
    except Exception:
        pass

    return None
