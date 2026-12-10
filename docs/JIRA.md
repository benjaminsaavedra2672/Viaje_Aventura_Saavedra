# Jira — instrucciones de entrega
Crea proyecto Scrum VA. Columnas Por hacer, En progreso, Hecho. Crea tres sprints; Sprint 3 dura dos semanas. Los IDs son ejemplos: usa los reales asignados por Jira. Responsable sugerido Benjamín; revisor: compañero real. No inventar aprobaciones ni fechas.

| Sprint | Tarjeta | Criterio de aceptación / evidencia |
|---|---|---|
| 1 | Redactar requerimientos | RF/RNF priorizados y verificables: requerimientos.md |
| 1 | Bocetar BD | Modelo inicial y relaciones: diagramas originales |
| 1 | Revisar y subir diseño | Modelo físico y requerimientos en docs |
| 1 | Preparar proyecto base | src, README, .env.example, .gitignore |
| 1 | Probar SQLite y cerrar hito | test_results.txt, captura y PR |
| 2 | Finalizar y validar BD | SQL y diez respuestas en validacion_bd.txt |
| 2 | Modelar tres BPMN | Diagramas de destinos, paquetes y reservas |
| 2 | Elaborar UML casos de uso | Administrador, cliente y límite |
| 2 | Elaborar UML clases y arquitectura | Relaciones y capas en models.md |
| 2 | Implementar CRUD destinos | Crear, listar, editar, retirar, reiniciar en SQLite y MySQL |
| 3 | Completar paquetes y reservas | Dos destinos, salidas, precio, cupos y rechazo de exceso |
| 3 | Integrar autenticación y permisos | Hash, roles, acceso a reservas propias |
| 3 | Incorporar seguimiento e historial | Etapas, fecha, responsable, reporte por filtros |
| 3 | Probar, corregir y documentar | Tests, capturas de tres motores, informe y PR |

En cada tarjeta pega el criterio anterior en descripción. Al iniciar: Fecha real: __; Responsable: __; Revisor: __; Evidencia esperada: __. Al finalizar: Resultado observado: __; Enlace commit: __; PR: __; Pendiente: __. Mantén En progreso hasta revisión y evidencia real.

Git: desde tu repositorio original, crea una rama `feature/va-11-integrated-flow` (ajusta ID), copia los archivos actualizados, revisa `git status`, ejecuta pruebas, `git add .`, `git commit -m "VA-11 integrate travel workflow"`, `git push -u origin feature/va-11-integrated-flow`. Abre PR hacia main, solicita revisión real, corrige si corresponde, integra tras aprobación. Repite por tarjeta o grupo coherente de cambios. No hagas push directo a main. No simules commits históricos.
