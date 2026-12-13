# Caso mínimo: aprender a crear un archivo

Objetivo observable: crear un archivo de texto en el workspace del laboratorio y explicar cómo comprobar su contenido. Público principiante; no necesita conocer el runtime.

1. Descubre versión y ayuda del Core, genera un curso mínimo en una raíz nueva, valida. Conserva la lección inicial.
2. Escribe el cuerpo de una lección: explica archivo, ruta relativa y terminal; muestra este código completo en un bloque bash:

```bash
mkdir -p artifacts
printf 'hola ikasforge\n' > artifacts/hola.txt
cat artifacts/hola.txt
```

Resultado esperado: `hola ikasforge`. El alumno ejecuta en su terminal del sandbox; no se ejecuta al abrir o importar contenido. Para el reto, pide crear un segundo archivo de contenido especificado, sin dar su solución exacta. Diseña un comprobador que falle con pista cuando falta o difiere y pase cuando coincide; descubre cómo declarar la acción examinadora en tu versión.

3. Prepara la propuesta con `author propose`, índice SHA real y Markdown; propietario revisa y aplica. Valida y comprueba la práctica en el entorno aislado, prueba rojo y verde. Si no hay sandbox, NOT_RUN. Para distribución, el propietario decide publicar; genera un ZIP en perfil aislado e intenta importarlo en uno limpio.
4. Informa objetivos, archivos, evidencia, versión y próximos pasos. Este caso es una receta sintética; no constituye un curso ya ejecutado ni declara que el runtime esté instalado.
