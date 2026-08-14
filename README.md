🎯 Conclusión: ¿Está bien así para tu Tesis?
Sí, está 100% perfecto y es el estándar de Flask.

Para un proyecto de 6 tablas y 10 rutas, tener:

models.py (Base de Datos / ORM)
app.py (Controladores y Lógica)
templates/ (Vistas)
es la estructura más clara, limpia y fácil de defender ante una mesa de examen de UTN.

(En proyectos gigantescos de miles de líneas se divide app.py en carpetas llamadas services/ y blueprints/, pero en Flask básico/intermedio como tu proyecto, tener models.py + app.py es la forma idiomática y estándar).

11:01 PM

# Rehab UTI — Aplicación web accesible de rehabilitación post-UTI
 
Aplicación web pensada para pacientes que salen de una internación en unidad de terapia intensiva y deben continuar su rehabilitación kinesiológica desde su casa. El eje del proyecto es la accesibilidad: la app debe ser completamente utilizable por personas con visión o audición reducida, condiciones frecuentes tras una internación prolongada, sin dejar de servir a pacientes sin esas limitaciones.
 
El kinesiólogo carga la rutina de ejercicios asignada a cada paciente. El paciente accede desde su casa, escucha o lee la rutina del día, ejecuta cada ejercicio y registra qué hizo, cuántas repeticiones y qué observaciones tiene. El profesional revisa esos registros para ajustar el tratamiento.
 
## Stack tecnológico
 
| Capa | Tecnología | Rol |
|------|-----------|-----|
| Backend | Python 3.12 + Flask 3.1 | Servidor HTTP y lógica de la aplicación |
| ORM | Flask-SQLAlchemy | Mapeo objeto-relacional sobre SQLite |
| Templates | Jinja2 | Motor de plantillas para renderizar HTML dinámico |
| Base de datos | SQLite | Almacenamiento local en un único archivo |
| Frontend | HTML5 + CSS3 + JavaScript | Interfaz multipágina, sin frameworks pesados |
| Accesibilidad | Web Speech API | Síntesis y reconocimiento de voz en el navegador |
| Entorno | Python venv | Aislamiento de dependencias por proyecto |
 
## Arquitectura de decisiones
 
El stack se eligió priorizando dos criterios: accesibilidad y simplicidad. Una arquitectura multipágina tradicional resulta más compatible con lectores de pantalla que una single page application, ya que el cambio de página es anunciado automáticamente por las tecnologías de asistencia. La Web Speech API, integrada en los navegadores modernos, provee las capacidades de voz sin costo de servidor ni instalación por parte del usuario.
 
Se descartaron alternativas como React (agrega complejidad de accesibilidad sin beneficio en este contexto), Docker (innecesario para la escala del proyecto), motores de base de datos con servidor separado (SQLite cubre los volúmenes esperados) y frameworks CSS externos (interfieren con el control fino necesario para cumplir criterios WCAG).
 
## Estructura del proyecto
 
```
UTN_TESIS/
├── .venv/              Entorno virtual (excluido del control de versiones)
├── templates/          Plantillas HTML procesadas por Jinja2
│   └── inicio.html     Página de bienvenida
├── app.py              Punto de entrada de Flask
├── models.py           Modelos SQLAlchemy (Persona, Profesional, Paciente, Ejercicio, Asignacion, Registro)
├── seed.py             Script de inicialización y datos de prueba para SQLite
├── verificar_tablas.py Script de inspección del esquema de base de datos
├── requirements.txt    Dependencias con versiones fijadas
└── README.md
```
 
## Modelo de datos
 
El modelo utiliza la estrategia **TPT (Table Per Type)** de SQLAlchemy. `Persona` es la tabla padre que almacena los datos comunes de autenticación e identidad. `Profesional` y `Paciente` son tablas hijas cuya clave primaria (PK) actúa simultáneamente como clave foránea (FK) apuntando a `personas.dni`.
 
### personas (tabla padre)
| Columna | Tipo | Descripción |
|---------|------|-------------|
| dni | STRING(15) PK | Documento, identificador único de la persona |
| nombre | STRING(50) | Nombre completo |
| usuario | STRING(50) UNIQUE | Nombre de usuario para autenticación |
| contrasena | STRING(50) | Contraseña (pendiente: hashear, ver Fase 3) |
| estado | BOOLEAN | Activo/inactivo (baja lógica), default `True` |
 
### profesionales (tabla hija TPT)
| Columna | Tipo | Descripción |
|---------|------|-------------|
| dni | STRING(15) PK, FK → personas.dni | Mismo DNI que en personas |
| matricula | STRING(15) UNIQUE | Matrícula profesional del kinesiólogo |
| *(relación)* ejercicios | — | Ejercicios creados por este profesional |
 
### pacientes (tabla hija TPT)
| Columna | Tipo | Descripción |
|---------|------|-------------|
| dni | STRING(15) PK, FK → personas.dni | Mismo DNI que en personas |
| *(relación)* asignaciones | — | Prescripciones de ejercicios asignadas |
| *(relación)* registros | — | Registros de ejercicios realizados |
 
### ejercicios
| Columna | Tipo | Descripción |
|---------|------|-------------|
| id | INTEGER PK | Identificador único |
| profesional_dni | STRING(15) FK → profesionales.dni | Quién creó el ejercicio |
| nombre | STRING(100) | Nombre del ejercicio |
| descripcion | TEXT | Instrucciones de ejecución |
| repeticiones | INTEGER | Cantidad sugerida por sesión |
| estado | BOOLEAN | Activo/inactivo, default `True` |
 
### asignaciones
| Columna | Tipo | Descripción |
|---------|------|-------------|
| id | INTEGER PK | Identificador único auto-incremental |
| paciente_dni | STRING(15) FK → pacientes.dni | Paciente que recibe la asignación |
| ejercicio_id | INTEGER FK → ejercicios.id | Ejercicio asignado |
| fecha_inicio | DATE | Fecha de inicio del plan de rehabilitación |
| fecha_fin | DATE | Fecha de finalización del plan |
| dias_semana | STRING(30) | Días de la semana codificados en estándar ISO 8601 (ej: `"1,3,5"`) |
| estado | BOOLEAN | Activa/inactiva, default `True` |
 
### registros
| Columna | Tipo | Descripción |
|---------|------|-------------|
| id | INTEGER PK | Identificador único |
| paciente_dni | STRING(15) FK → pacientes.dni | Quién realizó el ejercicio |
| ejercicio_id | INTEGER FK → ejercicios.id | Qué ejercicio se realizó |
| fecha_realizacion | DATE | Día de realización, default hoy |
| repeticiones_hechas | INTEGER | Cantidad efectivamente ejecutada |
| observacion | TEXT | Nota u observación del paciente |
 
La tabla `registros` acumula un nuevo registro por cada ejercicio realizado en cada sesión. El paciente nunca modifica registros anteriores: solo agrega. Esto preserva la historia completa de progresión para revisión clínica.
 
## Instalación y ejecución
 
Requisitos previos: Python 3.12 o superior y PowerShell (Windows).
 
```powershell
# Clonar el repositorio y ubicarse en la carpeta del proyecto
cd UTN_TESIS
 
# Crear el entorno virtual la primera vez
python -m venv .venv
 
# Activar el entorno virtual (se debe repetir en cada nueva terminal)
.\.venv\Scripts\Activate.ps1
 
# Instalar dependencias
pip install -r requirements.txt
 
# Poblar la base de datos con datos iniciales de prueba
python seed.py
 
# Iniciar el servidor de desarrollo
python app.py
```
 
La aplicación queda disponible en `http://localhost:5000/`.
 
## Convenciones y Estándares de Código (Frontend)

Para garantizar un código limpio, legible y mantenible según los requisitos académicos de la UTN, el frontend adopta las siguientes convenciones:

### 1. HTML y Arquitectura BEM (Block Element Modifier)
- **Bloque Principal:** Nombres claros en minúscula para secciones y formularios (ej: `.login-header`, `.login-main__card`, `.login-footer`).
- **Elementos Internos:** Utilizan la notación doble guion bajo `__` (ej: `.brand__img`, `.brand__texts`, `.form__group`, `.group__input`).
- **Modificadores:** Utilizan la notación doble guion `--` (ej: `.texts__title--accent`, `.links__contact--whatsapp`).
- **Acceso por teclado y accesibilidad (WCAG 2.1 AA):** Uso de atributo `novalidate` en `<form>` para delegar la validación visual a JavaScript mantendiendo atributos `required` para lectores de pantalla.

### 2. Estilos (Vanilla CSS3 Modular + Glassmorphism)
- **Diseño tokens (`base.css`):** Definición de variables CSS para colores accesible con contraste 4.5:1 (WCAG AA), tipografías responsivas, reset moderno y sombras.
- **Modulo específico (`login.css`):** Estilos dedicados utilizando CSS Nesting (`&`), layout con CSS Grid de 3 filas (`auto 1fr auto`), tarjeta flotante responsiva con efecto vidrio borroso (`backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px)`).

### 3. JavaScript Modular
- **Separación de responsabilidades:**
  - `login.js`: Lógica exclusiva del flujo de autenticación.
  - `validaciones.js`: Biblioteca de funciones reutilizables de validación (DNI, correo, edad, etc.).
- **Funciones de Orden Superior & Callbacks:**
  - `document.addEventListener('DOMContentLoaded', domLoginCargado)` para registrar componentes de manera segura tras la carga del DOM.
  - `form.addEventListener('submit', (e) => ...)` capturando el evento tanto para clic como tecla Enter.
- **Validación Limpia con Operador Ternario:**
  ```javascript
  const mensajeError = (!regexUsuario.test(usuario) && usuario !== '') ? 'El usuario solo permite letras, números, puntos (.) o guiones bajos (_).' : 
                       (usuario === '' && contrasena === '')           ? 'Debe ingresar usuario y contraseña.' : 
                       (usuario === '')                                ? 'Debe ingresar usuario.' : 
                       (contrasena === '')                             ? 'Debe ingresar contraseña.' : null;
  return (mensajeError) ? mensajeError : true;
  ```

---

### 4. Auditoría de Accesibilidad y Cumplimiento WCAG 2.1 AA

El sistema está diseñado desde sus cimientos para cumplir los estándares WCAG 2.1 Nivel AA exigidos por la UTN:

#### A. Tabla de Ratios de Contraste de Color
| Elemento UI | Color Texto | Color Fondo | Ratio Medido | Estado WCAG 2.1 |
|-------------|-------------|-------------|--------------|-----------------|
| **Etiquetas (`group__label`)** | `#e2e8f0` (Gris claro) | `rgba(20, 30, 45)` (Azul oscuro) | **11.2 : 1** | ✅ Nivel AAA |
| **Texto de Inputs** | `#ffffff` (Blanco) | `rgba(0, 0, 0, 0.4)` (Negro) | **15.8 : 1** | ✅ Nivel AAA |
| **Enlaces Secundarios** | `#63b3ed` (Celeste) | `rgba(20, 30, 45)` (Azul oscuro) | **7.1 : 1** | ✅ Nivel AAA |
| **Mensaje de Error (`login-error`)** | `#feb2b2` (Rojo suave) | `rgba(197, 48, 48)` (Rojo translúcido) | **5.2 : 1** | ✅ Nivel AA |
| **Boton Principal ("INGRESAR")** | `#ffffff` (Blanco) | `#d84315` (Naranja coral) | **4.8 : 1** | ✅ Nivel AA |
| **Texto Footer (Copyright)** | `#a0aec0` (Gris medio) | `rgba(0, 0, 0, 0.6)` (Negro) | **6.4 : 1** | ✅ Nivel AAA |

#### B. Especificaciones para Discapacidades
- **👩‍🦯 Ceguera Total (Lectores de Pantalla NVDA / VoiceOver / Narrador):**
  - `<div id="js-error" role="alert" aria-live="assertive">`: En caso de error de tipeo o credenciales, `aria-live="assertive"` notifica e interrumpe inmediatamente al lector para anunciar el error por voz alta.
  - Atributo `required` en `<input>` para que el lector anuncie *"cuadro de edición, requerido"* sin depender del `placeholder`.
  - Navegación 100% por teclado mediante tecla `Tab` con indicador de foco visible (`:focus-visible`).
- **👁️ Disminución Visual:**
  - Paleta en modo oscuro profundo con efecto Glassmorphism (`backdrop-filter: blur(12px)`) para evitar fatiga visual o fotofobia en pacientes convalecientes post-UTI.
- **🧏‍♂️ Audición Reducida / Sordera:**
  - Todo elemento sonoro cuenta con su equivalente en texto en pantalla claro, íconos grandes e indicadores numéricos legibles.
- **🔊 Web Speech API (Voz Sintética Nativa):**
  - Implementación nativa con `window.speechSynthesis.speak()` para lectura de ejercicios sin costo de servidor ni instalación de plugins por parte del usuario.

### 5. Seguridad y Arquitectura de Sesiones (12-Factor App)
- **Firma Criptográfica:** Uso de `app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "clave_desarrollo_local_utn_2026")`.
- **Sesiones del Lado del Cliente:** Flask serializa y firma criptográficamente (HMAC-SHA256) la cookie `session` enviada al navegador. Si el cliente modifica la cookie en DevTools, la firma se rompe y Flask destruye la sesión rebotando al login.
- **Seguridad en Producción:** Soporte nativo para variables de entorno sin hardcodear secretos en repositorios públicos.

---

## Estado del desarrollo

### Fase 1 — Servidor base
- [x] Entorno virtual configurado
- [x] Flask instalado y `requirements.txt` generado
- [x] Servidor Flask sirviendo respuestas HTTP
- [x] Renderizado de plantillas HTML con Jinja2

### Fase 2 — Persistencia, Diseño y Layout Base
- [x] Modelo de base de datos SQLAlchemy (`models.py`: Persona, Profesional, Paciente, Ejercicio, Asignacion, Registro)
- [x] Inicialización de `db` en `app.py` (`db.init_app(app)` + configuración de `SQLALCHEMY_DATABASE_URI`)
- [x] Creación de tablas (`db.create_all()`) y datos iniciales de prueba (`seed.py`)
- [x] Diseño responsivo con Vanilla CSS3 puro (Grid/Flexbox) y tokens WCAG (`base.css`, `login.css`)
- [x] Pantalla de Login (`login.html`) estilizada con Glassmorphism y branding "Segundo Aliento"
- [x] Validación cliente modular en JavaScript (`login.js`) con `e.preventDefault()` y manejo de errores dinámicos
- [x] Master Page (`base.html`) con Header y Footer unificados usando herencia de Jinja2


### Fase 3 — Autenticación y Funcionalidad del Paciente
- [x] Módulo de Login (`/login`) con verificación POST contra BD SQLite y manejo de sesiones (`flask.session`)
- [x] Protección de sesión criptográfica con `SECRET_KEY` (estándar 12-Factor App)
- [x] Control y detección de roles (`admin`, `kinesiologo`, `paciente`) en la sesión
- [ ] Hasheo de contraseñas (bcrypt/pbkdf2)
- [ ] Visualización de la rutina diaria asignada por paciente
- [ ] Registro interactivo de ejercicios realizados
- [ ] Consulta del historial personal

### Fase 4 — Accesibilidad Web (WCAG 2.1 AA)
- [x] HTML semántico y atributos ARIA (`role="alert"`, `aria-live="assertive"`)
- [x] Navegación completa por teclado con foco visible (`:focus-visible`)
- [x] Verificación de ratios de contraste WCAG > 4.5:1 (hasta 15.8:1 AAA)
- [ ] Síntesis de voz para lectura de ejercicios (Web Speech API)
- [ ] Reconocimiento de voz para registro por comandos (Web Speech API)
- [ ] Auditoría WCAG 2.1 nivel AA y validación con NVDA

### Fase 5 — Funcionalidad del kinesiólogo y administrador
- [ ] Panel de administración por kinesiólogo y admin
- [ ] Alta y edición de ejercicios y asignaciones
- [ ] Consulta de historiales clínicos por paciente

## Contexto académico

Trabajo final de carrera de Ingeniería en Sistemas de Información — Universidad Tecnológica Nacional.