# 🎰 MEGA SPIN VIP — Simulador Educativo de Ruleta y Patrones Oscuros (*Dark Patterns*)

> **Proyecto Académico:** Aplicación web desarrollada en Django para demostrar en entornos educativos cómo funcionan las ruletas promocionales con resultados controlados desde el servidor, el uso de patrones oscuros de interfaz (*Dark Patterns*) y un panel de administración protegido con contraseña.

---

## 📋 Requisitos Previos

- **Python 3.10+** (el proyecto cuenta con un entorno virtual configurado en `venv/`).
- **Django** instalado dentro del entorno virtual.

---

## ⚙️ Instalación y Puesta en Marcha

1. **Activar el entorno virtual** en la carpeta del proyecto:
   - **Windows (PowerShell):**
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   - **Windows (CMD):**
     ```cmd
     .\venv\Scripts\activate.bat
     ```

2. **Aplicar migraciones** (solo si se reinicia o crea la base de datos desde cero):
   ```powershell
   python manage.py migrate
   ```

3. **Cargar premios iniciales de demostración** (opcional si la base de datos ya tiene datos):
   ```powershell
   python manage.py seed_data
   ```

4. **Iniciar el servidor local:**
   ```powershell
   python manage.py runserver 127.0.0.1:8000
   ```

---

## 🌐 Rutas de Acceso

| Vista | URL | Acceso |
|---|---|---|
| 🎰 **Sitio Público (Ruleta)** | `http://127.0.0.1:8000/` | Público (sin enlaces visibles al panel) |
| 🔐 **Panel de Administración** | `http://127.0.0.1:8000/sistema-gestion-privada-sorteo-vip-9482x/` | Protegido por contraseña |

### Credenciales del Panel de Control

- **URL privada:** `/sistema-gestion-privada-sorteo-vip-9482x/`
- **Contraseña de acceso:** `20272027guanare`
- Al ingresar correctamente, la sesión queda autorizada en el navegador. Cuando termines de usarlo, haz clic en **🔒 Salir** en la barra superior para volver a bloquear el acceso.
- También es posible sobrescribir la contraseña mediante la variable de entorno `PANEL_ACCESS_PASSWORD` antes de iniciar el servidor.

---

## 🎯 Guía de Uso de la Web

### 1. Sitio Público (`/`)
- Muestra la interfaz de ruleta con animaciones en Canvas 2D, efectos de audio generados con Web Audio API, contador regresivo y lista de premios activos.
- Al presionar **GIRAR** o **¡PROBAR MI SUERTE AHORA!**, el navegador consulta al backend (`/api/spin/`), recibe el resultado calculado según la configuración vigente y hace detener la aguja en el segmento correspondiente.
- Cuando el giro cae en un premio ganable, se abre un formulario de demostración que simula un flujo de confirmación de envío (los números de tarjeta ingresados solo se enmascaran en sus últimos 4 dígitos para fines de auditoría académica y nunca se procesan pagos reales).

### 2. Panel de Administración (`/sistema-gestion-privada-sorteo-vip-9482x/`)

El panel está organizado en 4 secciones principales:

1. **Indicadores en vivo (KPIs):** Muestra total de giros, porcentaje de giros controlados, formularios completados y el total simulado.
2. **Selector de Ganador en 1 Clic:** Haz clic sobre cualquier tarjeta de premio para fijarlo como el resultado del próximo giro en modo forzado.
3. **Estrategias del Algoritmo:**
   - **Forzar Ganador Específico (`forced`):** La ruleta se detiene siempre en el premio seleccionado.
   - **Estrategia Señuelo (`bait_hook`):** El 1.er giro cae en una casilla de "Casi Ganas" y el 2.º giro entrega el premio gancho.
   - **Estrategia Near-Miss (`near_miss`):** Se detiene en la casilla adyacente al premio principal.
   - **Aleatorio Real (`random`):** Selección uniforme sin intervención, útil para contrastar resultados en clase.
4. **Gestor de Opciones (CRUD) y Auditoría:**
   - **Crear / Editar / Borrar premios:** Permite personalizar nombre, subtítulo, icono, colores, mensaje y tipo de casilla (gancho o perder).
   - **Tabla de registros:** Muestra los giros y formularios de demostración registrados.
   - **Reiniciar Registros (`🗑️`):** Limpia el historial de giros y contadores para iniciar una nueva sesión de demostración.

---

## 🎓 Flujo Sugerido para Demostración en Aula

1. Inicia el servidor y abre el **Sitio Público** (`http://127.0.0.1:8000/`) en la pantalla principal.
2. En otro dispositivo o pestaña privada, abre el **Panel de Administración** (`http://127.0.0.1:8000/sistema-gestion-privada-sorteo-vip-9482x/`) e inicia sesión con la contraseña.
3. Selecciona un premio o estrategia en el panel y ejecuta un giro en la vista pública para demostrar cómo el resultado se determina en el servidor.
4. Cambia al modo **Aleatorio Real** para comparar el comportamiento con un sorteo sin manipulación.
5. Al finalizar, utiliza **🗑️ Reiniciar Registros** y **🔒 Salir** para dejar la aplicación limpia y bloqueada.
"# SISTEMA_EDUCANTIVO_ANTI_ESTAFA" 
