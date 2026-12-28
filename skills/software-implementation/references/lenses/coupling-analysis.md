# Acoplamiento y reglas duplicadas

Simula un cambio de requisito. Identifica los lugares que tendrían que cambiar juntos y la consecuencia de olvidar uno.

- Estática. Nombre, tipo, significado, posición y algoritmo. Preferir argumentos nombrados, tipos de dominio y una regla compartida si los consumidores evolucionan juntos.
- Dinámica. Orden de ejecución, tiempo, valor e identidad. Encapsular la secuencia, ciclo de vida o confirmación cuando un consumidor deba recordar pasos invisibles.

Prioriza las relaciones fuertes, distantes y con muchos consumidores. Un punto de extensión no compensa si solo desplaza la coordinación. Entre procesos o lenguajes usa contratos y vectores versionados. Conserva una expectativa de prueba independiente de la implementación. Comprueba orden inverso, reintento o datos contradictorios según el riesgo.
