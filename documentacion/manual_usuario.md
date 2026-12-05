# Manual de Usuario - NutriCore

## 1. Descripcion general

**NutriCore** es una aplicacion de escritorio para la gestion y el seguimiento nutricional diario. Permite administrar usuarios con sus caracteristicas antropometricas, mantener un catalogo de alimentos naturales y procesados, registrar consumos diarios por momento de comida, evaluar el cumplimiento de objetivos nutricionales y generar reportes analiticos.

El sistema esta construido en Python 3.14 con PyQt6 bajo la arquitectura Modelo-Vista-Controlador (MVC), aplicando programacion orientada a objetos, programacion funcional (`map`, `filter`, `reduce`) y persistencia binaria mediante el modulo `pickle`.

---

## 2. Estructura del proyecto

- `main.py`: punto de entrada del sistema; calcula la ruta base absoluta e inicia la aplicacion.
- `modelo/`: entidades de dominio (`Persona`, `Alimento`, `AlimentoNatural`, `AlimentoProcesado`, `ConsumoNutricional`, `ItemConsumo`, `Comida`, `RegistroDiario`, `ObjetivoNutricional`, `EvaluacionObjetivo`), `ServicioReportes`, `SistemaNutricional`, `InterfazPersistencia`, `GestorPersistenciaArchivos`, `rutas.py` y `excepciones.py`.
- `ventanas/`: archivos de diseno de interfaz `.ui` creados para Qt Designer y sus modulos `.py` generados con `pyuic6`.
- `vista/`: clases de vista que enlazan los formularios generados, cargan recursos graficos por ruta absoluta y aplican reglas visuales.
- `controlador/`: controladores especializados (`ControladorAcceso`, `ControladorPrincipal`, `ControladorPersona`, `ControladorAlimento`, `ControladorConsumo`, `ControladorObjetivo`, `ControladorReporte`).
- `datos/`: carpeta creada automaticamente donde se almacenan `personas.pkl`, `alimentos.pkl` y `configuracion.pkl`.
- `imagenes/`: recursos graficos del sistema (`logo_nutricore.png`, `icono_registrar.png`, `icono_listar.png`, `icono_mostrar.png`, `icono_acerca_de.png`).

---

## 3. Como ejecutar el sistema

### Requisitos previos

- Python 3.14 instalado en el equipo.
- Biblioteca `PyQt6` instalada en el entorno virtual o interprete activo.

### Ejecucion desde terminal

Ubicado en la carpeta raiz del proyecto:

```powershell
.venv\Scripts\python.exe main.py
```

Si ejecuta con el interprete global que tenga `PyQt6` instalado:

```powershell
python main.py
```

En la primera ejecucion, si la carpeta `datos/` o los archivos `.pkl` no existen, NutriCore los crea automaticamente utilizando rutas absolutas calculadas desde la ubicacion real del proyecto y genera una cuenta de demostracion junto con un catalogo inicial de alimentos.

---

## 4. Inicio de sesion y roles de acceso

1. Al abrir NutriCore aparece la ventana **Inicio de sesion**, que contiene unicamente los campos **Usuario / Cedula**, **Contrasena** y el boton **Ingresar**.
2. Para ingresar como **Administrador** utilice:
   - **Usuario / Cedula:** `admin`
   - **Contrasena:** `admin`
   La cuenta `admin` mantiene siempre estas credenciales fijas.
3. Para los usuarios registrados por el administrador:
   - En su **primer ingreso**, el usuario accede con su **cedula** como usuario y su **cedula** como contrasena.
   - Al validar el primer ingreso, se muestra una ventana flotante obligatoria para establecer su nueva contrasena personal (distinta a su cedula).
   - En los siguientes ingresos utilizara su cedula y su nueva contrasena personal.
4. Segun la cuenta autenticada:
   - Si ingresa como **admin**, se abre el **Panel de Administracion**.
   - Si ingresa como **usuario**, se abre la ventana de seguimiento nutricional personal.

---

## 5. Panel de Administracion

Al iniciar sesion con credenciales de administrador se accede al modulo administrativo, desde donde es posible:

- **Consultar reportes generales del sistema:**
  - Cantidad total de usuarios regulares, administradores y cuentas registradas.
  - Distribucion de usuarios por sexo y edad promedio.
  - Distribucion de usuarios por objetivo nutricional (Perdida de peso, Ganancia de masa, Mantenimiento).
  - Cantidad de alimentos en catalogo (naturales y procesados).
  - Total de jornadas registradas y promedio calorico global.
  - Tabla resumen por usuario con dias registrados, dias cumplidos, promedio calorico y ultimo peso.
- **Registrar, modificar y eliminar cualquier usuario:**
  - Presione **Registrar usuario** para crear nuevas cuentas (de usuario o administrador).
  - Seleccione una cuenta en la tabla y presione **Modificar usuario** para editar sus datos o rol, o **Eliminar usuario** para darla de baja (por seguridad no se puede eliminar la cuenta que mantiene la sesion activa).
- **Administrar el catalogo global de alimentos:** mediante el boton **Catalogo de alimentos**.
- **Cambiar de cuenta:** desde **Archivo -> Cerrar sesion / Cambiar cuenta** puede volver a la pantalla de acceso e ingresar con cualquier cuenta registrada.

---

## 6. Ventana de usuario y seguimiento nutricional

Una vez autenticado como usuario regular se abre la ventana principal de seguimiento, donde encontrara:

- **Barra de menu superior:** acceso organizado a `Archivo`, `Perfil`, `Alimentos`, `Consumo`, `Reportes` y `Ayuda`.
- **Barra de herramientas:** accesos rapidos con iconos a consumo diario, catalogo de alimentos, objetivos, reportes y acerca del sistema.
- **Panel de resumen:** muestra la persona en seguimiento, su tasa metabolica basal (TMB), gasto energetico total (GET), meta diaria de calorias y macronutrientes, y el resumen del consumo registrado hoy.
- **Botones de acceso directo:** botones centrales para abrir cada modulo con un clic.

Para cambiar de cuenta sin cerrar la aplicacion, use **Archivo -> Cerrar sesion / Cambiar usuario**.

---

## 7. Catalogo de alimentos

Desde **Alimentos -> Registrar alimento** o **Alimentos -> Alimentos**:

- Puede registrar **Alimentos naturales** (indicando grupo alimenticio y origen: Vegetal, Animal o Mineral) o **Alimentos procesados** (indicando marca, sodio en mg, azucares anadidos en g y sellos de advertencia).
- Defina la porcion de referencia en gramos (por ejemplo `100.0 g`) y los valores base de calorias, proteinas, carbohidratos y grasas.
- Desde la ventana **Catalogo de Alimentos** puede filtrar por texto o tipo (`Todos`, `Natural`, `Procesado`), modificar alimentos existentes o eliminar los que ya no requiera.

---

## 8. Registro de consumo diario e historial

Desde **Consumo diario**:

1. Seleccione la **Fecha** (formato `dd/MM/yyyy`) y verifique o actualice el **Peso del dia (kg)** con el boton **Guardar peso**.
2. Elija el **Momento** (`Desayuno`, `Almuerzo`, `Cena` o `Merienda`), seleccione un **Alimento** del catalogo, indique la **Cantidad (g)** consumida y presione **Agregar**.
3. El sistema calcula automaticamente calorias, proteinas, carbohidratos y grasas proporcionales a los gramos ingresados.
4. Puede seleccionar una fila de la tabla de alimentos del dia para **Modificar gramos** o **Quitar alimento**, o usar **Eliminar dia completo** para borrar toda la jornada.
5. En el panel derecho (**Historial de dias registrados**) puede hacer clic sobre cualquier fecha guardada para revisar su detalle, totales del dia y observaciones de cumplimiento.

---

## 9. Objetivos y evaluacion nutricional

Desde **Objetivos**:

- Consulte la **TMB** y el **GET** calculados automaticamente a partir de los datos antropometricos y nivel de actividad de la persona.
- Seleccione el objetivo deseado:
  - **Perdida de peso:** aplica un deficit calorico configurable (100 a 1000 kcal) y prioriza proteina alta.
  - **Ganancia de masa:** aplica un superavit calorico configurable (100 a 1000 kcal).
  - **Mantenimiento:** ajusta las metas al gasto energetico total.
- Presione **Aplicar objetivo** para recalcular y guardar las metas diarias de calorias y macronutrientes.
- En la seccion inferior seleccione cualquier fecha y presione **Evaluar dia** para conocer el estado de cumplimiento, porcentajes alcanzados y situaciones detectadas (deficit severo, exceso calorico, bajo aporte proteico, exceso de carbohidratos o grasas).

---

## 10. Reportes nutricionales

Desde **Reportes** seleccione uno de los seis reportes disponibles y presione **Generar reporte**:

1. **Alimentos altos en calorias (Filtro):** lista alimentos del catalogo filtrados por umbral minimo de calorias y por tipo (`Todos`, `Natural`, `Procesado`).
2. **Dias con incumplimiento nutricional (Filtro):** muestra las jornadas en las que la proteina diaria estuvo por debajo del minimo definido o no se cumplio la meta del objetivo.
3. **Consumo por momento de comida (Agrupacion):** agrupa y suma calorias y macronutrientes entre Desayuno, Almuerzo, Cena y Merienda.
4. **Promedio y acumulado en rango de fechas (Calculo):** calcula el promedio calorico diario y los totales acumulados dentro del periodo seleccionado.
5. **Comparativa meta vs ingesta real (Cruce):** contrasta la meta calorica de la persona frente al consumo real fecha por fecha, mostrando porcentaje de cumplimiento y observaciones.
6. **Ranking de alimentos por nutriente (Cruce):** ordena los alimentos mas aportantes en el historial segun el nutriente elegido (`Calorias`, `Proteinas`, `Carbohidratos` o `Grasas`) y el limite configurado.
