# Guía de Estudio Resuelta Daniel Cejudo

Cejudo

## 1. Cómputo en la nube

### Ejercicio 1.1. Clasificación de servicios

1. IaaS / Público: El proveedor ofrece la infraestructura (VMs) al público. La

universidad construye su SaaS sobre ella, pero consume IaaS.
2. IaaS / Privado: OpenStack es una plataforma para proveer infraestructura como

servicio dentro de un centro de datos propio (nube privada).
3. SaaS / Comunitario: Es un software listo para usarse (SaaS) compartido por una

comunidad con intereses comunes (alcaldías).
4. FaaS (PaaS) / Público: La plataforma gestiona la ejecución del código Python

basado en eventos sin administrar servidores.
5. SaaS / Público: Software administrado por el proveedor y consumido a través de la

web por el público en general.
6. Híbrido: Combina infraestructura en un centro de datos propio (privado) con el uso

de un proveedor (público) para escalabilidad (Cloud Bursting).

### Ejercicio 1.2. Disponibilidad compuesta

La fórmula en serie es A = ∏ Ai. La fórmula en paralelo es A = 1 − ∏(1 − Ai).

1. Una instancia: A = 0.999 (Proxy) × 0.995 (API) × 0.9995 (BD) = 0.9935 (99.35%).

Tiempo de caída = (1 − 0.9935) × 30 días × 24h × 60m = 0.0065 × 43200 = 280.8 minutos al mes.
2. Dos réplicas de API en paralelo: Aapi_paralelo = 1 − (1 − 0.995)2 = 1 − 0.000025 =

0.999975. Atotal = 0.999 × 0.999975 × 0.9995 = 0.99847 (99.85%). Tiempo de caída = (1 − 0.99847) × 43200 = 66.1 minutos al mes.
3. Límite y mejora: El proxy (99.9%) es ahora el componente más débil. La mejora

sería agregar un balanceador de carga redundante de alta disponibilidad. Duplicar la base de datos no es igual que duplicar la API porque la BD tiene estado; requeriría replicación de datos, lo cual introduce latencia y posibles problemas de consistencia (split-brain), mientras que la API es "stateless" (sin estado).

### Ejercicio 1.3. Volumen de datos IoT y cómputo en el borde

1. Directo a la nube: Mensaje = 200 bytes × 1.3 = 260 bytes por 10s.

Por sensor al día = 260 × 8640 = 2,246,400 bytes. Volumen diario total = 5000 × 2,246,400 = 11,232,000,000 bytes = 11.23 GB. Volumen anual = 11.232 × 365 = 4099.68 GB ≈ 4.10 TB. Ancho de banda = 11,232,000,000 bytes/día × 8 bits / 86400 s = 1.04 Mbps.
2. Gateway en el borde: Mensaje = 120 bytes × 1.3 = 156 bytes por minuto.

Por sensor al día = 156 × 1440 = 224,640 bytes. Volumen diario = 5000 × 224,640 = 1,123,200,000 bytes = 1.12 GB. El factor de reducción es de 10x.
3. Riesgos: (1) Punto único de falla (si cae el gateway, se pierden los 5000 sensores);

(2) Pérdida de resolución de datos. No sería aceptable en sistemas críticos en tiempo real (ej. control de maquinaria) donde un pico de temperatura de 2 segundos deba disparar un apagado inmediato de emergencia.

### Ejercicio 1.4. Responsabilidad compartida ante un incidente


-  (i) Falla disco físico: Proveedor (IaaS). 
-  (ii) Vulnerabilidad OS (OpenSSL): Cliente. En IaaS, el cliente administra el sistema

operativo. 
-  (iii) Bucket público: Cliente. La correcta configuración de acceso siempre es

responsabilidad del cliente.

Cambios: Si migrara a FaaS o SaaS, el incidente (ii) pasaría a ser responsabilidad del

proveedor, ya que en esos modelos el proveedor administra la capa del sistema operativo y

ejecución. El incidente (iii) sigue siendo del cliente porque las políticas de datos y de

negocio siempre las define el usuario sin importar el modelo.

## 2. Contenedores y orquestadores

### Ejercicio 2.1. Diagnóstico de un Dockerfile

Caché: Al cambiar main.py, se invalida la capa COPY . (línea 4). Esto fuerza a reconstruir las capas 5 (pip install), 6 y
7. Tardará más de 120s. Corrección: Mover la copia de dependencias antes del código fuente: COPY requirements.txt . RUN pip install -r requirements.txt

1. COPY . .
2. Capa inútil: La línea 6 (rm -rf) se ejecuta en una capa separada, ocultando los

archivos pero sin borrarlos físicamente de la capa anterior (donde se hizo el apt-get), por lo que la imagen no reduce su tamaño. Corrección: RUN apt-get update && apt-get install -y gcc libpq-dev && rm -rf /var/lib/apt/lists/*
3. Problema PID 1: La forma shell (CMD comando) ejecuta /bin/sh -c como PID
1. El

shell no pasa las señales (como SIGTERM) al proceso hijo. Corrección: Usar la forma exec: CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"].

Multi-stage: FROM python:3.12-slim AS builder RUN apt-get update && apt-get install -y gcc libpq-dev COPY requirements.txt . RUN pip wheel --no-cache-dir --no-deps --wheel-dir /usr/src/app/wheels -r requirements.txt FROM python:3.12-slim COPY --from=builder /usr/src/app/wheels /wheels RUN pip install --no-cache /wheels/* COPY . /code

4. CMD ["uvicorn", "app.main:app"]

.dockerignore: .git, __pycache__, *.pyc, venv, .env.

**CAPTURAS**

![Imagen 1](imagenes/guia_estudio/imagen_01.png)

![Imagen 2](imagenes/guia_estudio/imagen_02.png)

### Ejercicio 2.2. Reparto de CPU con cgroups

El anfitrión tiene 2 núcleos (200% de capacidad). Los pesos totales de CPU shares son

1024 + 2048 + 512 = 3584.

1. Multihilo (sin tope):

A = (1024 / 3584) × 2 = 0.57 núcleos (57%). B = (2048 / 3584) × 2 = 1.14 núcleos (114%). C = (512 / 3584) × 2 = 0.28 núcleos (28%).
2. Un solo hilo (tope de 1 núcleo): B pide 1.14 pero su límite físico por ser de un solo

hilo es 1.0 núcleo. Sobra 0.14. Este sobrante se reparte entre A y C según su proporción (1024:512, o sea 2:1). A recibe = 0.57 + (2/3 × 0.14) = 0.66 núcleos. C recibe = 0.28 + (1/3 × 0.14) = 0.33 núcleos.
3. Si B y C están ociosos: A recibe el 100% de lo que pida (1 o 2 núcleos

dependiendo de sus hilos). Las "shares" solo actúan bajo contención de recursos. A diferencia de --cpus 0.5, que impone un límite estricto ("techo") en todo momento, los shares aseguran un mínimo ("piso") bajo presión.
4. Límites rígidos: --cpu-period=100000 y --cpu-quota=150000 (es decir, 150,000 µs por

cada periodo de 100,000 µs).

### Ejercicio 2.3. Planificación de memoria y bin packing

1. Límite de Memoria: Uso base = 60 MB + (4 × 150 MB) = 660 MB. Límite con 25%

de margen = 660 × 1.25 = 825 MB. Si el contenedor rebasa este límite, el kernel de Linux invocará el OOM Killer y matará el proceso principal del contenedor (error 137).
2. Planificación de nodos: Capacidad útil por nodo = 4 GB − 0.5 GB = 3.5 GB (3584

MB). Réplicas por nodo = ⌊3584 / 825⌋ = 4 réplicas por nodo. Para 14 réplicas necesitamos ⌈14 / 4⌉ = 4 nodos. Para que sobreviva la caída de 1 nodo sin perder capacidad, los nodos restantes (N − 1) deben poder alojar las 14 réplicas. Si caen de 4 a 3 nodos, 3 × 4 = 12 réplicas (insuficiente). Por lo tanto, necesitamos (N − 1) ≥ 4, lo que da 5 nodos.
3. Efecto cascada: Si el límite sube a 1 GB (1024 MB), el número de réplicas por nodo

baja a ⌊3584 / 1024⌋ = 3 réplicas por nodo. Ahora, 14 réplicas exigen ⌈14 / 3⌉ = 5 nodos de base, y 6 nodos para tolerancia a fallas. Un ligero incremento en el límite fuerza a gastar en muchos más servidores por ineficiencia de empaquetado.

### Ejercicio 2.4. Volúmenes y permisos UID/GID

1. Causa numérica: El directorio en el host pertenece al UID 0 (root) y tiene permisos

755 (escritura sólo para el UID 0). El contenedor ejecuta el proceso como UID
1000. Dado que 1000 ≠ 0, el kernel deniega la escritura. Linux no lee el nombre "app", sólo el ID numérico.
2. Correcciones: (1) Ejecutar chown 1000:1000 /srv/uploads en la máquina host. (2) Usar

un script de arranque en el contenedor que corra temporalmente como root, ejecute el chown en la carpeta mapeada y luego haga un downgrade de privilegios con su - app. Usar chmod 777 es peligroso porque da acceso de escritura y ejecución a cualquier usuario del sistema host, violando principios de seguridad.
3. Volúmenes nombrados: Si se usa un volumen nombrado vacío administrado por

Docker (-v mi_vol:/data/uploads), Docker copia inicialmente el contenido y los permisos exactos de la carpeta de la imagen al volumen, por lo que hereda correctamente al propietario "app" (UID 1000).

**CAPTURA**

![Imagen 3](imagenes/guia_estudio/imagen_03.png)

### Ejercicio 2.5. Depuración de un Deployment y Service en Kubernetes

1. Mismatch de etiquetas: El Deployment crea pods con app: api-web, pero el Service

busca app: api. Consecuencia: El Service no enviará tráfico a los pods. Corrección: Igualar el selector del Service a app: api-web.
2. Mismatch de puertos: El Service apunta al targetPort: 80, pero el contenedor expone

el containerPort:
8000. Consecuencia: Tráfico rechazado. Corrección: Cambiar targetPort del Service a 8000.
3. Etiqueta del Deployment: template.metadata.labels tiene app: api-web, lo que debe

coincidir con matchLabels. (Está correcto en el código, pero el selector del Service fallaba).
4. Uso de etiqueta `latest`: Consecuencia: K8s no sabrá cuándo actualizar los pods si

se empuja un nuevo 'latest' (porque la cadena de texto de la imagen no cambia), haciendo imposible un rollback determinista. Corrección: Usar un tag específico (ej. api:v1.2.3 o un hash de commit).
5. Liveness Probe hacia la BD: Si la BD se satura o se ralentiza temporalmente, la

sonda de liveness fallará. Consecuencia (Falla en cascada): K8s reiniciará *todos* los pods de la API asumiendo que murieron. Al reiniciar simultáneamente, abrirán ráfagas de conexiones a la BD (Connection Storm), terminando de colapsarla. Corrección: Liveness debe verificar solo si el proceso HTTP vive (ej. /healthz simple).

Se debe usar Readiness Probe para consultar la BD, sacando al pod del balanceador sin matarlo.

**CAPTURA**

![Imagen 4](imagenes/guia_estudio/imagen_04.png)

![Imagen 5](imagenes/guia_estudio/imagen_05.png)

### Ejercicio 2.6. Aritmética de actualizaciones progresivas

1. K8s redondea surge hacia arriba (2.5 → 3) y unavailable hacia abajo (2.5 → 2).

Máximo de Pods simultáneos: 10 + 3 =
13. Mínimo de Pods disponibles: 10 − 2 = 8.
2. Doce tareas, actualizadas en lotes de
3. Esto resulta en 4 lotes. Cada lote tarda 20s

en levantar. Entre lotes, Docker Swarm impone un --update-delay de 15s. Tenemos 3 retrasos (después del lote 1, 2 y 3). Duración = (4 lotes × 20s) + (3 retrasos × 15s) = 80 + 45 = 125 segundos.
3. Durante los 125s, las versiones vieja y nueva conviven. Si renombran campos en el

JSON, la interfaz de los clientes que consume la API empezará a fallar aleatoriamente dependiendo a qué réplica le toque la petición. La técnica blue-turquoise-green soluciona esto desplegando primero una versión transitoria (turquoise) que acepta y emite ambos formatos de JSON. Una vez estabilizada, se despliega la verde final que solo usa el formato nuevo.

### Ejercicio 2.7. Quórum y zonas de disponibilidad

1. Con N=1,2(T=0); N=3,4(T=1); N=5,6(T=2); N=7(T=3). 4 nodos no es mejor que 3

porque tolera exactamente el mismo número de caídas (1), pero exige que 3 nodos estén de acuerdo para el quórum en vez de 2, lo que aumenta la latencia de escritura y la probabilidad de un bloqueo.

2. Con 5 nodos (3+2), si cae la zona con 3 nodos, quedan
2. El quórum requiere
3. El

clúster colapsa. Con tres zonas (2+2+1), si cae cualquier zona, quedan al menos 3 nodos (3, 3 o 4), garantizando la supervivencia del quórum.
3. Sin quórum se bloquea la capa de orquestación: no se pueden lanzar, escalar ni

actualizar servicios. Sin embargo, el plano de datos sobrevive: los contenedores existentes siguen corriendo y el descubrimiento de red (mesh) que ya estaba configurado sigue enrutando el tráfico.

### Ejercicio 2.8 y 2.9. Puertos y Descubrimiento

2.8. Agotamiento de puertos: Rango: 60999 − 32768 + 1 = 28,232 puertos. Retenidos 60s

en TIME_WAIT. Tasa máx = 28232 / 60 = 470 conexiones/s. A 600 req/s habrá fallos. Con el

nuevo rango de 40,001 puertos (25000 a 65000) → 40001 / 60 = 666 req/s (suficiente).

Precaución: ningún servicio interno debe escuchar en un puerto mayor a
25000. Solución

real: Implementar Connection Pooling (Keep-Alive) en la app para no cerrar el TCP en cada

petición.

2.9. Descubrimiento: Lado del cliente: el cliente tiene la lógica de balanceo, cuesta 1 salto

de red (hop), pero el cliente está acoplado al registro (requiere SDK/librerías específicas).

Lado del servidor: el balanceo se centraliza en un proxy (ej. Kube-proxy), cuesta 2 saltos, no

hay acoplamiento y maneja mejor la muerte de instancias porque el cliente solo ve una IP

estática. Service ClusterIP de Kubernetes es del lado del servidor. DNS de Docker

Compose es híbrido/servidor.

### Ejercicio 2.10. Endurecimiento

Montar /var/run/docker.sock le da al contenedor acceso a la API del daemon de Docker, el

cual se ejecuta como root. Un usuario malicioso podría ejecutar un ataque mandando un

comando al socket para crear un contenedor privilegiado que monte el sistema de archivos

raíz de la máquina anfitriona y modifique /etc/shadow.

Comando de ataque: curl -X POST --unix-socket /var/run/docker.sock ... -d '{"Image":"alpine",

"Binds":["/:/host"]}' ...

Corrección (Mínimo Privilegio): docker run -d --cap-drop ALL --read-only --tmpfs /tmp --tmpfs

/run dashboard:1.0

**CAPTURA**

![Imagen 6](imagenes/guia_estudio/imagen_06.png)

![Imagen 7](imagenes/guia_estudio/imagen_07.png)

## 3. Modelo de cómputo sin servidor (Serverless)

### Ejercicio 3.1. FaaS frente a una máquina virtual

1. Costo por invocación: Costo fijo ($0.20 / 1,000,000) + Costo tiempo (512/1024 GB

× 0.200s × $0.0000166667) = $0.0000002 + $0.00000166667 = $0.000001866 al mes. Punto de equilibrio: $70 / $0.000001866 ≈ 37.5 millones de invocaciones al mes (equivale a unas 14.5 peticiones/s).
2. Cambio de memoria: 1 GB × 0.110s × $0.0000166667 = $0.000001833 +

$0.0000002 = $0.000002033. El costo subió, así que el punto de equilibrio bajará (~34.4M). Aún convendría el cambio si la experiencia del usuario (bajar de 200 a 110ms) genera más retención que justifique el minúsculo costo adicional.

3. Costos ignorados: A favor de FaaS: no se pagan sueldos para parchear OS, y

maneja picos (spikes) sin gastar en aprovisionamiento excesivo temporal. A favor de VM: costo de la pasarela (API Gateway) que en FaaS suele ser costosa, o transferencias de red internas.

### Ejercicio 3.2. Concurrencia y arranque en frío

1. Ley de Little: L = λ × W = 300 peticiones/s × 0.250 s = 75 concurrentes. Con el

límite en 50, se rechazarán (throttling) o encolarán peticiones. El rendimiento máximo será 50 / 0.250 = 200 peticiones/s.
2. Latencia promedio = (0.98 × 80ms) + (0.02 × 980ms) = 78.4 + 19.6 = 98 ms. El

percentil 99 estará dentro de ese 2% de arranques fríos, por lo que p99 ≈ 980 ms. El promedio engaña porque dice que la app es "rápida", pero 1 de cada 50 usuarios sufre una experiencia terrible.
3. Técnicas: (1) Concurrencia provisionada (Provisioned Concurrency): mantiene

instancias "tibias", pero destruye el beneficio de "costo 0 al estar ocioso". (2) Usar lenguajes compilados más ligeros (Go, Rust): reduce el tamaño y la inicialización, pero requiere reescribir código.

### Ejercicio 3.3. Diseño orientado a eventos e idempotencia

1. Defecto: Al escribir "mini-..." en el mismo bucket, se lanza el evento de nuevo,

invocando la función de nuevo, en un bucle infinito que explotará tu factura. Se debe usar un bucket diferente o un prefijo de filtrado estricto.
2. Duplicación: Un evento "al menos una vez" significa que el servicio de nube puede

entregar el mismo evento S3 dos veces por error de red. Para hacer la función idempotente, se debe usar INSERT ... ON CONFLICT DO NOTHING en SQL (o equivalente) usando el ETag del archivo original como llave única.
3. Política IAM segura (mínimo privilegio):

{"Effect": "Allow", "Action": ["s3:GetObject", "s3:PutObject"], "Resource": "arn:aws:s3:::bucket-fotos/*"}
4. Inyección: Si alguien sube un archivo llamado '); DROP TABLE fotos; --.jpg, ejecutará

código malicioso. Se corrige forzando el uso de parámetros tipados (Prepared Statements / ORM) en vez de interpolar strings en Python (f-strings).

### Ejercicio 3.4. ¿Sin servidor o contenedores?


-  (a) Webhook de pagos (200/día): FaaS. Tráfico mínimo y esporádico. Escala a cero

y sale gratis en el tier gratuito. 
-  (b) Juego multijugador WebSocket (40 min): Contenedores. FaaS suele tener

límites duros de duración (ej. 15 minutos en Lambda) e impiden conexiones persistentes abiertas mucho tiempo. 
-  (c) Transcodificación (2 horas): Contenedores / Tareas en lote. Sobrepasa el

tiempo límite máximo de FaaS. 
-  (d) API de catálogo (800 req/s, 50ms p99): Contenedores. Tráfico alto predecible

hace que una VM/Contenedor sea drásticamente más barata por segundo de CPU, y evita los latigazos de latencia por "arranques en frío" protegiendo el p99.

## 4. Agilidad y DevOps

### Ejercicio 4.1. Métricas DORA a partir de una bitácora

1. Frecuencia: 10 despliegues en 10 días = 1/día.

Tasa de falla: 3 fallas / 10 despliegues = 30%. Tiempo de restauración (MTTR): (40 + 120 + 20) / 3 = 60 min. Tiempo de entrega: Media = (3+5+2+26+4+6+3+8+1+30)/10 = 8.8 horas. Mediana = 3.5 horas. Conviene reportar la mediana para evitar que valores atípicos (26 y 30 h) distorsionen la métrica normal.
2. Relación: Los despliegues más grandes (26 y 30 horas de desarrollo) fallaron o

causaron problemas complejos. "Lotes grandes aumentan el riesgo". La práctica recomendada es Integración Continua agresiva: dividir el trabajo en ramas muy cortas y desplegar lotes pequeños y frecuentes.
3. La métrica más débil es la Tasa de Fallas (30%), que es inaceptablemente alta.

Acción de mejora: Añadir pasos obligatorios de pruebas de integración y escaneos de calidad de código en el Pipeline bloqueando el paso a producción.

### Ejercicio 4.2. Revisión de un pipeline de GitHub Actions

1. El comando echo "Token: ${{ secrets.REGISTRY_TOKEN }}" expone el secreto en texto

claro en los logs públicos del CI.
2. Pasar la clave por la bandera CLI (-p en docker login) permite que el secreto se lea

en el historial o lista de procesos. (Usar --password-stdin).
3. Hacer push con la etiqueta latest impide rastrear qué código corre en producción (no

hay inmutabilidad ni versionado claro). 4. pytest || true hace que las pruebas fallen silenciosamente sin quebrar el pipeline.

Producción recibirá código roto.
5. La actualización a Kubernetes (kubectl set image) se ejecuta sin haber configurado

un archivo Kubeconfig ni proveer autenticación al clúster, por lo que fallará.

### Ejercicio 4.3 y 4.4. Pipelines e Idempotencia

4.3 Ruta crítica: La ruta más larga a través de las dependencias es: Checkout (0.5) →

Construir (4) → Pruebas Integración (8) → Escaneo (3) → Publicar (1) → Staging (2) →

Smoke (2) = 20.5 minutos (Ojo, el escaneo corre en paralelo, así que la ruta 0.5 + 4 + 8 + 1

+ 2 + 2 = 17.5m). Reducir las pruebas unitarias a la mitad no sirve de nada para el tiempo

total, porque no están en la ruta crítica que dicta el cuello de botella.

4.4 Idempotencia: (a) Un shell que hace un echo >> agregará la línea 10 veces al archivo

de configuración, corrompiéndolo. Idempotencia significa que ejecutar el código 1 vez

genera el mismo estado final que ejecutarlo 100 veces. (b) Reescribir con el módulo sysctl

de Ansible que ajusta los valores de forma segura sin duplicar: sysctl:

name=vm.max_map_count value=262144 state=present.

## 5. Desarrollo para móviles

### Ejercicio 5.1. El event loop de Dart

Salida: A, C, D, B, E.

Justificación: El código síncrono corre primero (A). Future manda (B) a la cola de eventos.

scheduleMicrotask manda (C) a la cola de microtareas, al igual que la resolución inmediata

Future.value().then() (D). El await Future.delayed suspende main y agenda el temporizador (E)

al final de la cola de eventos. El Event Loop limpia toda la cola de microtareas antes de

pasar a los eventos: por eso salen C y D. Luego ejecuta los eventos regulares: primero el B

que ya estaba, y finalmente resuelve el Timer retomando a main para imprimir E.

### Ejercicio 5.2. Bloqueo del hilo principal en Android

1. La ejecución causará un bloqueo inmediato y lanzará una excepción

NetworkOnMainThreadException cerrando la app de golpe. Si se desactiva por fuerza, y la red tarda 8 segundos, el SO lanzará la pantalla de bloqueo ANR (Application Not Responding).

Código corregido con corrutinas: viewModelScope.launch { try { val json = withContext(Dispatchers.IO) { URL("...").readText() } lista.adapter = LibrosAdapter(parsear(json)) } catch(e: Exception) { /* Manejo de error UI */ }

2. }
3. Si se rota la pantalla, la Actividad (UI original) se destruye. En el código malo, el

callback causará una fuga de memoria (Memory Leak) intentando pintar un objeto muerto. En la versión (b), como se usa viewModelScope, la tarea sobrevive a la rotación unida al ciclo de vida lógico de los datos.

**CAPTURA**

![Imagen 8](imagenes/guia_estudio/imagen_08.png)

### Ejercicio 5.3 y 5.4. Red y caché móvil

5.3 Backoff: La espera de cada salto k (0 al 4) sin jitter es: 200ms, 400ms, 800ms, 1600ms,

3200ms. Total acumulado = 6.2 segundos. El "Full Jitter" ayuda a evitar el problema del

"Rebaño en estampida" (Thundering Herd) cuando todos los clientes móviles pierden y

recuperan la red al mismo tiempo e intentan pegar al servidor en el exacto mismo

milisegundo. Por seguridad, no se deben reintentar automáticamente métodos HTTP que no

son idempotentes (como POST de compras o registros) porque corren el riesgo de cobrar

o crear registros dos veces si el problema era un timeout ciego.

5.4 Caché (ETag): Sin caché: 20 descargas × 400 KB = 8000 KB (8 MB diarios). Con ETag:

Descarga total dos veces (800 KB) + recibe 18 mensajes 304 vacíos de 0.5 KB (9 KB).

Consumo = 809 KB diarios. Esta reducción de un orden de magnitud salva el plan de datos

y batería del usuario.

5.5 Secretos: La ofuscación solo cambia nombres de variables a letras ininteligibles, pero

las cadenas de texto literales (strings) se mantienen íntegras en el binario compilado de

APK/IPA y cualquier atacante puede extraerlas. Solución: Un API Key privado de cobros

nunca debe estar en el frontend. La app debe autenticarse contra tu propio Backend (BFF),

y tu Backend en la nube es el que interactúa con la plataforma de pagos de forma invisible y

segura.

## 6. Problemas integradores

### Ejercicio 6.1. Invernaderos (End to End)

1. Arquitectura:


  -  Recepción (MQTT/IoT) a través de Contenedores en PaaS o Managed K8s

(carga alta de conexiones persistentes). 
  -  Alertas (Temperatura > 35) mediante Modelo FaaS/Serverless escuchando

un stream (EventBridge/Kafka) (muy barato, ideal para reacciones de milisegundos sin programar daemons). 
  -  Base de Datos: Un servicio administrado TimeSeries para retención profunda

a bajo costo de operaciones (el equipo no sabe de infraestructura).
2. Estimación: 40 * 25 = 1000 sensores. Tasa = 33.3 peticiones/seg.

Volumen = 1000 * 150 bytes * 2 * 60 * 24 * 365 = 157.68 GB anuales.
3. CI/CD & Riesgos: CI que construya imágenes (GitHub Actions → ECR), y CD

haciendo Rolling Updates (tolerancia 0 a downtime en control climático). Riesgo principal 1: Crecer la BD a años de retención provocará lentitud (Mitigación: índices por tiempo y políticas de retención Data-Tiering). Riesgo 2: Personal inexperto (Mitigación: 0 máquinas manuales, usar todo SaaS o PaaS).
