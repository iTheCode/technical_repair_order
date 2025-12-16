# Sistema de Órdenes de Reparación

Prueba tecnica sobre implementacion de arquitectura hexagonal

## Estructura del proyecto

```
src/
├── domain/           # El corazón del sistema
├── application/      # Casos de uso y orquestación
└── infrastructure/   # Todo lo que depende del mundo exterior
```

### Domain (src/domain/)

Aquí vive toda la lógica de negocio. No tiene ni idea de que existe FastAPI, PostgreSQL o cualquier otra herramienta.

**entities/**

- `repair_order.py` - El agregado principal. Maneja el ciclo de vida completo de una orden de reparación.
- `service.py` - Representa un servicio dentro de la orden (ej: cambio de aceite, reparación de motor).
- `component.py` - Los componentes necesarios para cada servicio (ej: filtro de aceite, bujías).
- `authorization.py` - Maneja las autorizaciones de pago y sus versiones.
- `event.py` - Eventos de dominio para auditoría.

**value_objects/**

- `money.py` - Implementé Money como value object porque no quiero errores de redondeo ni comparaciones raras con floats. Cada instancia es inmutable
- `event.py` - Domain events que se generan cuando pasa algo importante.

**services/**

- `authorization_calculator.py` - Calcula el monto autorizado basado en la regla: autorizar 10% más del subtotal estimado.
- `cost_validator.py` - Valida si el costo real está dentro del límite autorizado (5%). Si se pasa, requiere reautorización.

**enums/**

- `order_status.py` - Los estados posibles de una orden (CREATED, DIAGNOSED, AUTHORIZED, etc).
- `event_type.py` - Tipos de eventos para auditoría.
- `operation_type.py` - Tipos de operaciones (LABOR, COMPONENT).
- `error_code.py` - Códigos de error para las excepciones.
- `order_status_response.py` - Estados simplificados para las respuestas de la API.

**exceptions/**

- `domain_exceptions.py` - Excepciones específicas del dominio. Cada una tiene un código de error y un mensaje claro.

**ports/**

- `repositories/repair_order_repository.py` - Interface para persistir órdenes. El dominio define qué necesita, la infraestructura lo implementa.
- `services/order_service_port.py` - Port para servicios de aplicación.

### Application (src/application/)

Aquí es donde se coordinan los casos de uso.

**use_cases/**

- `create_order.py` - Crear una nueva orden
- `add_service.py` - Agregar un servicio a la orden
- `set_diagnosed.py` - Marcar orden como diagnosticada
- `authorize_order.py` - Autorizar una orden (calcula montos)
- `set_in_progress.py` - Empezar el trabajo
- `set_real_cost.py` - Actualizar costos reales durante el trabajo
- `try_complete.py` - Intentar completar (puede requerir reautorización)
- `reauthorize.py` - Reautorizar si se excedió el límite
- `deliver_order.py` - Entregar el vehículo
- `cancel_order.py` - Cancelar la orden
- `base.py` - Clase base para todos los use cases

Los separé así porque cada operación es independiente y tiene su propia lógica de validación. Es más fácil de mantener y testear.

**dtos/**

- `command_dto.py` - DTOs para los comandos que vienen de afuera
- `response_dto.py` - DTOs para las respuestas. Mapeo del dominio a lo que necesita la API

**handlers/**

- `command_handler.py` - Recibe comandos y los mapea al use case correcto. Es como un router interno

**services/**

- `order_application_service.py` - Servicio de aplicación que coordina los use cases

### Infrastructure (src/infrastructure/)

Todo lo que depende del mundo exterior: bases de datos, APIs, frameworks.

**api/**

- `main.py` - Punto de entrada de FastAPI. Configura CORS, docs, timezone
- `routes/commands_router.py` - Endpoints REST. Un endpoint por operación
- `schemas/` - Pydantic schemas para request/response. Validan lo que entra y sale
- `dependencies.py` - Inyección de dependencias para los endpoints

**persistence/**

- `database.py` - Configuración de SQLAlchemy y sesiones
- `models/` - Modelos de SQLAlchemy (tablas). Uno por cada entidad del dominio
- `mappers/` - Mappers entre entidades de dominio y modelos de BD. Esto es clave para mantener el dominio limpio
- `repositories/repair_order_repository_impl.py` - Implementación real del repositorio usando SQLAlchemy

**adapters/**

- `in_memory_repository.py` - Repositorio en memoria para tests. No toca la BD real

## Decisiones técnicas

### ¿Por qué SQLAlchemy?

ORM decente para Python. Los mappers me permiten mantener el dominio independiente del esquema de BD.

### ¿Por qué Alembic?

Manejo de migraciones. Necesito versionar los cambios del esquema.

### ¿Por qué separar mappers?

El dominio usa dataclasses simples. La BD usa modelos de SQLAlchemy. Los mappers traducen entre ambos mundos. Si cambio el esquema de BD, solo toco los mappers.

### ¿Por qué domain events?

Necesito auditoría de todo lo que pasa con una orden. Los eventos me dan un log inmutable de cada cambio.

### ¿Por qué máquina de estados?

El flujo de una orden es complejo: CREATED -> DIAGNOSED -> AUTHORIZED -> IN_PROGRESS -> COMPLETED -> DELIVERED. Con transiciones validadas evito estados inválidos.

## Ejecutar con Docker (recomendado)

La forma más fácil de correr todo es con docker-compose. Ya viene con PostgreSQL configurado y listo.

```bash
# Levantar todo (BD + API)
docker-compose up -d

# Ver los logs
docker-compose logs -f

# Bajar todo
docker-compose down

# Bajar y borrar los datos de la BD también
docker-compose down -v
```

**Nota**: El docker-compose ya corre las migraciones automáticamente al iniciar, no necesitas hacer nada más.

## Ejecutar sin Docker (desarrollo local)

Si prefieres correrlo directo sin containers:

```bash
# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
# Editar .env con tu configuración de PostgreSQL

# Ejecutar migraciones
alembic upgrade head

# Ejecutar la API
uvicorn src.infrastructure.api.main:app --reload
```

## Servicio y Documentación

La API estará disponible en http://localhost:8000

Documentación interactiva: http://localhost:8000/docs

## Tests

```bash
# Todos los tests
pytest tests/

# Si estás usando docker-compose, puedes correr los tests dentro del container:
docker-compose exec app pytest
```

## Como testear con cURL

```bash
curl --location 'http://127.0.0.1:8000/api/v1/commands' \
--header 'Content-Type: application/json' \
--data '{
   "commands":[
      {
         "op":"CREATE_ORDER",
         "ts":"2025-03-01T09:00:00Z",
         "data":{
            "order_id":"R001",
            "customer":"ACME",
            "vehicle":"ABC-123"
         }
      },
      {
         "op":"ADD_SERVICE",
         "ts":"2025-03-01T09:05:00Z",
         "data":{
            "order_id":"R001",
            "service":{
               "description":"Engine repair",
               "labor_estimated_cost":"10000.00",
               "components":[
                  {
                     "description":"Oil pump",
                     "estimated_cost":"1500.00"
                  }
               ]
            }
         }
      },
      {
         "op":"SET_STATE_DIAGNOSED",
         "ts":"2025-03-01T09:10:00Z",
         "data":{
            "order_id":"R001"
         }
      },
      {
         "op":"AUTHORIZE",
         "ts":"2025-03-01T09:11:00Z",
         "data":{
            "order_id":"R001"
         }
      },
      {
         "op":"SET_STATE_IN_PROGRESS",
         "ts":"2025-03-01T09:15:00Z",
         "data":{
            "order_id":"R001"
         }
      },
      {
         "op":"SET_REAL_COST",
         "ts":"2025-03-01T09:20:00Z",
         "data":{
            "order_id":"R001",
            "service_index":1,
            "real_cost":"15000.00",
            "completed":true
         }
      },
      {
         "op":"TRY_COMPLETE",
         "ts":"2025-03-01T09:25:00Z",
         "data":{
            "order_id":"R001"
         }
      }
   ]
}'
```

## Reglas de negocio importantes

- **Autorización inicial**: Se autoriza el subtotal estimado + 10%
- **Validación de exceso**: Si el costo real supera por más de 5% el monto autorizado, requiere reautorización
- **Transiciones de estado**: Están validadas. No puedes saltar estados
- **Servicios**: Solo se pueden agregar antes de autorizar
- **Costos reales**: Solo se pueden actualizar cuando está IN_PROGRESS o WAITING_FOR_APPROVAL
- **Cancelación**: Posible en cualquier estado excepto DELIVERED

## Configuración

Variables en `.env`:

- `DATABASE_URL` - URL de conexión a PostgreSQL

## Base de datos

PostgreSQL. El esquema se maneja con Alembic.

Tablas principales:

- `repair_orders` - Órdenes de reparación
- `services` - Servicios por orden
- `components` - Componentes por servicio
- `authorizations` - Historial de autorizaciones
- `domain_events` - Log de eventos
