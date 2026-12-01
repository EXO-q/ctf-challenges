# Write-up: Ransom? Not Today

- **Categoría:** Reverse Engineering
- **Dificultad:** Fácil

---

# Estructura del reto

```text
challenge.zip/
├── decryptor.c
└── FLAG.txt.encrypted
```

# Información del reto

## Descripción

> Un descuido en Internet terminó con mi computadora infectada por un ransomware. Todos mis archivos fueron cifrados y el atacante dejó un supuesto programa de descifrado, pero no logro entender cómo funciona. ¿Podrás analizarlo y recuperar mis archivos?

## Objetivo

Recuperar el archivo `FLAG.txt` original a partir del archivo cifrado `FLAG.txt.encrypted` y el programa `decryptor.c`.

# Análisis inicial

Al compilar y ejecutar `decryptor.c`, el programa muestra un mensaje y solicita una clave:

```text
¿Qué le pasó a mi computadora?

Tus archivos importantes han sido encriptados.
Documentos, fotos, videos... todo lo que considerabas valioso ahora es inaccesible; pero, seamos honestos: en realidad, solo nos importaba un archivo. Un simple documento de texto llamado 'FLAG.txt'.

¿Puedo recuperar mi archivo?

Por supuesto. Después de todo, esto es una CTF, no el fin del mundo. Aunque te advertimos que puede que te tome algo de tiempo.
Solo necesitarás ingresar la clave correcta.

¿Cómo obtengo la clave?

¡No podrás! Quizá sea mejor pasar al siguiente reto. ¿El código fuente? Digamos que está tan ofuscado que ni siquiera nosotros entendemos qué escribimos.

> Clave:
```

## Problema principal

El código fuente de `decryptor.c` presenta dos capas de ofuscación que dificultan su análisis:

1. **Falta de formato:** Todo el código está escrito en una sola línea.
2. **Nombres ilegibles:** Variables y funciones usan identificadores como `X0A`, `X0B`, `X0R` o `X0Q`

## Estrategia de solución

### 1. Mejorar la legibilidad

Para facilitar el análisis, se puede aplicar un formato automático que reorganice la indentación y la estructura del código.

#### Herramientas recomendadas

| Herramienta | Cómo usarla |
|-------------|--------------|
| **VS Code** | Extensión C/C++ → Botón derecho → "Format Document" |
| **clang-format** | Ejecutar en terminal: `clang-format -i decryptor.c` |

### 2. Cambio de enfoque

No es necesario analizar a profundidad todo el código ofuscado. Dado que el programa promete descifrar archivos, debe existir una función dedicada a esa tarea en alguna parte.

1. Localizar en la función `main()` la condicional que valida la clave ingresada por el usuario
2. Identificar la función responsable del descifrado de archivos
3. Eliminar la condicional, de modo que el programa ejecute `X0R()` sin importar la clave proporcionada

---

# Función principal `main()`

La condicional `if (strcmp(...) == 0x0)` contiene el bloque encargado del descifrado de archivos (cuando la clave ingresada por el usuario es correcta).

```c
int main()
{
  char X0S[X0B];
  char X0T[X0B];
  int X0U;

  X0M();
  
  // ... Código omitido

  if (strcmp(X0S, X0T) == 0x0)
  {
    X0R(); // Descifrado de archivos

    printf(
      "\x41\x63\x63\x65\x73\x6F\x20\x61\x20\x27"
      "\x46\x4C\x41\x47\x2E\x74\x78\x74\x27\x20"
      "\x63\x6F\x6E\x63\x65\x64\x69\x64\x6F\x2E\n"
    );
  }
  
  // ... Código omitido
}
```

# Función `X0R()`

Esta función es el núcleo del descifrado.

```c
void X0R(void)
{
  FILE *X1B;
  long X1C;
  char *X1D;

  X1B = fopen("FLAG.txt.encrypted", "rb");
  if (X1B == NULL)
    return;

  // ... Código omitido
}
```

# Modificación del código

A continuación, se muestra el código modificado completo en la función `main()`.

```c
int main()
{
  char X0S[X0B];
  char X0T[X0B];
  int X0U;

  X0M();
  
  strcpy(X0T, (const char *)X0D);

  X0N(X0T);
  X0Q(X0T);

  X0N(X0T);
  X0Q(X0T);

  /*
  do
  {
    printf("%s", (const char *)X0C);
    X0U = X0J(X0S, X0B);
  } while (!X0U);
  */

  X0R();

  return 0;
}
```

## Resumen de cambios realizados

| Línea/Sección | Acción | Motivo |
|---------------|--------|--------|
| Solicitud de clave (`do-while`) | Comentada | Evita pedir entrada al usuario |
| Condicional `if (strcmp(...))` | Eliminada | Elimina la barrera que bloqueaba `X0R()` |
| `X0R()` | Se deja sin modificar | Se ejecuta directamente al final de `main()` |

# Resultado final

Al compilar y ejecutar esta versión modificada (`decryptor_modificado.c`). El programa descifra automáticamente `FLAG.txt.encrypted` y genera `FLAG.txt` en texto plano.

```bash
gcc decryptor_modificado.c -o sol.out
./sol.out
```

# Flag

```text
HL4{n0_N3c351t45_3NT3nD3r_50L0_3j3Cut4R}
```