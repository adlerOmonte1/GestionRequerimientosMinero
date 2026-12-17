# M01 · Acceso, usuarios y catálogos · Diagrama de actividad

Acceso y administración: el recorrido completo del módulo, con un carril por participante. El detalle de cada paso está en los [diagramas de secuencia](README.md#secuencia-un-diagrama-por-caso-de-uso).

```mermaid
flowchart TD
    subgraph USR["Usuario del sistema"]
        A1(["Inicio"]) --> A2["Ingresa usuario y contraseña"]
        A9["Pide recuperar la contraseña"]
    end
    subgraph SIS["Sistema"]
        A3{"¿Cuenta bloqueada o desactivada?"}
        A4{"¿Credenciales válidas?"}
        A5["Suma intento fallido y audita"]
        A6{"¿5 intentos?"}
        A7["Bloquea temporalmente"]
        A8["Crea sesión y muestra el menú del perfil"]
        A10["Envía enlace de uso único, mismo mensaje exista o no el correo"]
    end
    subgraph ADM["Administrador"]
        B1["Gestiona usuarios, catálogos y parámetros"]
        B2["Restablece la contraseña con clave temporal"]
    end
    A2 --> A3
    A3 -- sí --> A2
    A3 -- no --> A4
    A4 -- no --> A5 --> A6
    A6 -- sí --> A7 --> A2
    A6 -- no --> A2
    A4 -- sí --> A8 --> Z(["Fin"])
    A2 -. olvidó la clave .-> A9 --> A10
    A10 -. no llega el correo .-> B2
    A8 -. perfil Administrador .-> B1
```
