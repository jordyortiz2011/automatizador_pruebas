# language: es
Característica: Gestion de Usuarios del Sistema
  Como usuario del sistema Contable Contador SQL 2026
  Quiero gestionar usuarios del sistema
  Para controlar el acceso y permisos de los operadores

  @1.2_usuarios @crear
  Escenario: Crear nuevo usuario
    Dado que el sistema esta conectado al modulo "1_2_Usuarios"
    Cuando ejecuto la prueba "crear_usuario" con los siguientes datos:
      | campo            | valor            |
      | codigo           | ZZPRUEBA         |
      | nombre           | Usuario Test     |
      | apellido_paterno | Paterno          |
      | apellido_materno | Materno          |
      | email            | prueba@test.com  |
    Entonces la prueba debe ser exitosa

  @1.2_usuarios @modificar
  Escenario: Modificar usuario existente
    Dado que el sistema esta conectado al modulo "1_2_Usuarios"
    Cuando ejecuto la prueba "modificar_usuario" con los siguientes datos:
      | campo        | valor        |
      | codigo       | nombre       |
      | nuevo_nombre | NUEVO NOMBRE |
    Entonces la prueba debe ser exitosa

  @1.2_usuarios @eliminar
  Escenario: Eliminar usuario existente
    Dado que el sistema esta conectado al modulo "1_2_Usuarios"
    Cuando ejecuto la prueba "eliminar_usuario" con los siguientes datos:
      | campo  | valor    |
      | codigo | ZZPRUEBA |
    Entonces la prueba debe ser exitosa
