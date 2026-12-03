# Consultorio Médico — Sistema de Agenda, Pacientes, Médicos y Citas

**Opción elegida:** Opción 4 — Clínica / consultorio  
**Materia:** Tópicos Avanzados de Programación · Unidad 1 (Proyecto final)  
**Estudiante:** *[Completar con tu nombre]* · **Usuario GitHub:** *[Completar con tu usuario]*

---

## Descripción

Aplicación de escritorio desarrollada en Python con **Tkinter / ttk** y **SQLite 3** para administrar la operación diaria de un consultorio médico. Permite autenticar usuarios del sistema por rol (`administrador` u `operador`) con contraseñas cifradas mediante **SHA-256**, gestionar los catálogos de **Pacientes** y **Médicos**, programar y dar seguimiento a **Citas médicas** evitando traslapes de horario o el uso de registros inactivos, y generar reportes operativos de citas del día y citas vencidas no atendidas con exportación a CSV.

---

## Requisitos

- **Python 3.10 o superior** (probado en Python 3.12.10).
- **Tkinter / ttk** y **SQLite 3** (`sqlite3`), incluidos en la biblioteca estándar de Python.
- Archivo de dependencias: [`requirements.txt`](./requirements.txt) (no requiere paquetes externos).

---

## Instalación y ejecución

### 1. Clonar o descargar el proyecto

```bash
git clone <URL_DEL_REPOSITORIO>
cd "app escritorio"
```

### 2. Verificar la versión de Python

```bash
python --version
```

### 3. Ejecutar la aplicación

```bash
python main.py
```

También puede abrirse directamente en Windows haciendo doble clic en el acceso directo **`Consultorio Médico.lnk`** ubicado en la carpeta raíz del proyecto.

> **Base de datos automática (RF-1):** La primera vez que se ejecuta `main.py`, la aplicación crea automáticamente el archivo `consultorio.db` en la raíz del proyecto, construye todas las tablas e índices con `PRAGMA foreign_keys = ON` y carga los datos de prueba iniciales.

### 4. Ejecutar pruebas automatizadas

```bash
python -m unittest discover -s tests -v
```

---

## Usuarios de prueba

| Usuario | Contraseña | Rol | Estado | Alcance |
| :--- | :--- | :--- | :--- | :--- |
| `admin` | `admin123` | `administrador` | Activo | Acceso total, incluida la gestión de usuarios del sistema. |
| `operador` | `oper123` | `operador` | Activo | Gestión de pacientes, médicos, citas, reportes y bitácora. **No gestiona usuarios del sistema.** |
| `recepcion_inactiva` | `inactivo123` | `operador` | Inactivo | Usuario de prueba para validar el bloqueo de acceso a cuentas inactivas. |

> Las contraseñas nunca se almacenan en texto plano; se guardan con hash SHA-256 con salt (`salt$sha256_hex`) generado con `hashlib`.

---

## Modelo de datos

```mermaid
erDiagram
    usuarios_sistema {
        INTEGER id PK
        TEXT username UK
        TEXT password_hash
        TEXT rol
        INTEGER activo
    }
    pacientes {
        INTEGER id PK
        TEXT folio UK
        TEXT nombre
        TEXT telefono
        TEXT fecha_nacimiento
        INTEGER activo
    }
    medicos {
        INTEGER id PK
        TEXT cedula UK
        TEXT nombre
        TEXT especialidad
        INTEGER activo
    }
    citas {
        INTEGER id PK
        INTEGER paciente_id FK
        INTEGER medico_id FK
        TEXT fecha
        TEXT hora
        TEXT motivo
        TEXT estado
    }
    bitacora {
        INTEGER id PK
        INTEGER usuario_id FK
        TEXT username
        TEXT accion
        TEXT entidad
        TEXT detalle
        TEXT fecha_hora
    }

    pacientes ||--o{ citas : "agenda"
    medicos ||--o{ citas : "atiende"
    usuarios_sistema ||--o{ bitacora : "registra"
```

### Tablas implementadas en SQLite (`consultorio.db`)

- **`usuarios_sistema`**: `(id, username UNIQUE, password_hash, rol ['administrador'|'operador'], activo [0|1])` — Cuentas del personal que accede a la aplicación.
- **`pacientes`**: `(id, folio UNIQUE, nombre, telefono, fecha_nacimiento, activo [0|1])` — Padrón maestro de pacientes (Entidad A).
- **`medicos`**: `(id, cedula UNIQUE, nombre, especialidad, activo [0|1])` — Catálogo maestro de médicos (Entidad B).
- **`citas`**: `(id, paciente_id FK, medico_id FK, fecha, hora, motivo, estado ['programada'|'atendida'|'cancelada'])` — Movimiento de negocio que relaciona paciente y médico; incluye índice único parcial sobre `(medico_id, fecha, hora) WHERE estado != 'cancelada'` y `ON DELETE RESTRICT`.
- **`bitacora`**: `(id, usuario_id FK, username, accion, entidad, detalle, fecha_hora)` — Registro de auditoría de eventos (extra funcional).

### Datos de prueba iniciales sembrados

- **9 pacientes** (`PAC-001` a `PAC-009`), incluyendo 1 paciente inactivo (`PAC-009`).
- **6 médicos** (`CED-104521` a `CED-641209`), incluyendo 1 médico inactivo (`CED-641209`).
- **5 citas**: citas vigentes (`programada` hoy y futura), **1 cita problemática** (`programada` con fecha anterior a hoy para el reporte de vencidas no atendidas), 1 cita `atendida` y 1 cita `cancelada`.

---

## Funcionalidades y reglas de negocio

### Catálogos CRUD (Pacientes y Médicos)
- Alta, listado en `Treeview`, búsqueda en tiempo real por múltiples campos, filtro de "Solo activos", edición en formulario modal (`Toplevel`), activación/desactivación lógica y eliminación protegida.
- **Integridad referencial:** No se permite eliminar (ni desactivar si tienen citas `programada`s) a pacientes o médicos con citas asociadas; el sistema muestra un error explicativo e indica cancelar o desactivar según corresponda.
- **Manejo de duplicados y formatos:** Validación de campos vacíos, teléfono válido, formato de fecha ISO (`YYYY-MM-DD`) y captura de `sqlite3.IntegrityError` para folios/cédulas/usuarios duplicados.

### Proceso de negocio: Citas médicas + JOIN
- Listado construido con `INNER JOIN` entre `citas`, `pacientes` y `medicos`, con filtros por texto, estado y fecha.
- **Reglas implementadas en `services/cita_service.py`:**
  1. No se pueden agendar dos citas para el mismo médico en la misma fecha y hora (si la cita previa fue `cancelada`, el horario vuelve a quedar disponible).
  2. No se permite agendar citas a pacientes o médicos inactivos.
  3. No se permite agendar citas en fechas pasadas (`fecha < hoy`) desde la aplicación.
  4. Transiciones válidas de cierre: `programada` → `atendida` o `cancelada` (con confirmación `messagebox`). **Una cita cancelada no puede atenderse** y una cita atendida no cambia de estado.

### Reportes operativos
- **Citas Vencidas (No Atendidas):** Citas con `estado = 'programada'` y `fecha < hoy`.
- **Citas del Día:** Citas agendadas para la fecha de hoy (o cualquier fecha ISO consultada).
- **Resumen por Médico:** Consulta SQL con `LEFT JOIN` y `GROUP BY` mostrando totales, programadas, atendidas, canceladas y vencidas por médico.

---

## Estructura del proyecto

```text
app escritorio/
├── main.py                      # Punto de entrada de la aplicación Tkinter
├── Consultorio Médico.lnk       # Acceso directo de Windows a la aplicación
├── requirements.txt             # Requisitos (solo biblioteca estándar Python 3.10+)
├── README.md                    # Documentación del proyecto
├── .gitignore                   # Exclusiones de caché, venv y archivos .db
├── assets/
│   └── consultorio.ico          # Icono de la aplicación y del acceso directo
├── db/
│   ├── __init__.py
│   └── database.py              # Conexión SQLite, PRAGMA foreign_keys = ON, tablas y semilla
├── models/
│   ├── __init__.py
│   ├── exceptions.py            # Excepciones de validación, negocio, autenticación e integridad
│   ├── usuario.py               # Clase de dominio UsuarioSistema
│   ├── paciente.py              # Clase de dominio Paciente
│   ├── medico.py                # Clase de dominio Medico
│   ├── cita.py                  # Clases de dominio Cita y CitaDetalle (JOIN)
│   └── bitacora.py              # Clase de dominio RegistroBitacora
├── repositories/
│   ├── __init__.py
│   ├── usuario_repo.py          # SQL para usuarios_sistema
│   ├── paciente_repo.py         # SQL para pacientes
│   ├── medico_repo.py           # SQL para medicos
│   ├── cita_repo.py             # SQL + INNER JOIN / LEFT JOIN para citas y reportes
│   └── bitacora_repo.py         # SQL para bitácora
├── services/
│   ├── __init__.py
│   ├── container.py             # Inyección de dependencias (DB -> Repos -> Services)
│   ├── validators.py            # Validadores compartidos (ISO fecha, HH:MM, teléfono, texto)
│   ├── auth_service.py          # Login, bloqueo de inactivos y registro de sesión
│   ├── usuario_service.py       # Reglas de cuentas (restringido a rol administrador)
│   ├── paciente_service.py      # Reglas de negocio CRUD e integridad de pacientes
│   ├── medico_service.py        # Reglas de negocio CRUD e integridad de médicos
│   ├── cita_service.py          # Reglas de agenda, horarios, activos y cierre de citas
│   ├── reporte_service.py       # Reportes del día, vencidas, resumen y exportación CSV
│   └── bitacora_service.py      # Auditoría de acciones
├── ui/
│   ├── __init__.py
│   ├── theme.py                 # Gestor de tema Claro / Oscuro (ttk.Style)
│   ├── widgets.py               # Centrado de ventanas y Treeview con scroll y etiquetas
│   ├── login_window.py          # Ventana de inicio de sesión
│   ├── main_window.py           # Ventana principal con menú, barra lateral y sesión
│   ├── pacientes_view.py        # CRUD de pacientes + diálogo Toplevel
│   ├── medicos_view.py          # CRUD de médicos + diálogo Toplevel
│   ├── citas_view.py            # Listado JOIN de citas, filtros, cierre y diálogo Toplevel
│   ├── reportes_view.py         # KPIs, reportes operativos y exportación CSV
│   ├── usuarios_view.py         # Gestión de usuarios (solo administrador)
│   └── bitacora_view.py         # Visor de bitácora de auditoría
├── tests/
│   └── test_consultorio.py      # Pruebas unitarias e integración (unittest)
└── docs/
    ├── login.png
    ├── pacientes_crud.png
    ├── citas_join.png
    └── reportes.png
```

---

## Notas y extras implementados

- **Extras funcionales incluidos (A.6):**
  1. **Exportar CSV del reporte:** Permite guardar tanto las citas vencidas como las citas del día en formato `.csv` con codificación UTF-8 BOM (`utf-8-sig`).
  2. **Bitácora de acciones:** Registra automáticamente inicios/cierres de sesión, intentos fallidos, altas, ediciones, cambios de estado, eliminaciones y exportaciones CSV.
  3. **Tema Claro / Oscuro:** Cambiable en caliente desde el menú *Apariencia* o el botón superior derecho de la ventana principal.
- **Datos de prueba en fechas pasadas:** La cita de prueba vencida (`PAC-003` con `fecha = hoy - 3 días`) se siembra directamente al inicializar la base para demostrar el reporte de citas no atendidas cuya fecha ya pasó; la capa de servicio bloquea crear nuevas citas en fechas pasadas salvo el parámetro interno `allow_past=True` reservado para pruebas.
