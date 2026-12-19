# Normas del equipo

## Definition of Done

Una tarea o historia de usuario está terminada cuando:

1. El código está en una rama propia y se ha integrado en `main` mediante una Pull Request.
2. La Pull Request ha sido revisada y aprobada por otro miembro del equipo.
3. `python -m pytest` pasa sin errores y la funcionalidad nueva tiene al menos una prueba (unitaria o funcional).
4. Los tres checks de GitHub Actions (compilación, pruebas unitarias y pruebas funcionales) están en verde en la Pull Request (si cambia `src/` o `tests/`).
5. El código sigue la guía de estilo (PEP 8, nombres en español y descriptivos).
6. La aplicación arranca con `python main.py` y la funcionalidad se ha probado a mano.
7. Si cambia algo que ve el usuario, el README está actualizado.
8. La tarea está en estado *Closed* en Taiga.

## Ramas

- `main`: siempre estable. Nadie hace commits directamente en `main`.
- Una rama por tarea, creada desde `main`:
  - `feature/<descripcion-corta>` para funcionalidades nuevas
  - `fix/<descripcion-corta>` para errores
  - `docs/<descripcion-corta>` para documentación
- Al terminar: Pull Request a `main`, revisión de otro compañero, *merge* y borrar la rama.

## Commits

Formato: `tipo: descripción en presente` (Conventional Commits). Si el commit corresponde a una tarea de Taiga, se añade su número al final.

| Tipo | Uso |
|---|---|
| `feat` | funcionalidad nueva |
| `fix` | corrección de errores |
| `test` | pruebas |
| `docs` | documentación |
| `refactor` | cambios de código sin cambiar el comportamiento |
| `chore` | configuración, dependencias |

Ejemplos:

```
feat: añadir carga de ficheros CSV (TG-12)
test: probar la limpieza de valores anómalos (TG-14)
fix: corregir el MAPE cuando la demanda es cero (TG-20)
```

## Estilo de código

- PEP 8.
- Nombres de funciones, variables y clases en español.
- Separar la interfaz (`interfaz.py`) de la lógica (`datos.py`, `modelos.py`, `evaluacion.py`).
