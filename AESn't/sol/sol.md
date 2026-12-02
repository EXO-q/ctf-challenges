# Información general

## Atributos generales

| Atributo   | Descripción |
| ---------- | ----------- |
| Título     | AESn't      |
| Categoría  | Crypto      |
| Dificultad | Hard        |

## Enunciado

Un investigador que desconfía de NIST construyó su propia variante de AES y publicó un manifiesto desafiando a cualquiera a descifrar su mensaje. Adjunto encontrarás su publicación, junto con la clave y el secreto cifrado.

## Archivos

### `publicacion.txt`

He implementado mi propia versión de AES.

No fue sencillo. Tuve que familiarizarme con varios conceptos matemáticos que son la base del algoritmo, y comprenderlos de verdad antes de tocar una sola línea. Pero lo logré.

Esto me da una ventaja sobre otras implementaciones: no sabes cuáles son los parámetros que elegí. No podrás descifrar mis mensajes aunque conozcas mi clave y mi texto cifrado.

Sé lo que estás pensando: ¿cambiar el estándar no introduce vulnerabilidades criptográficas? La respuesta es que no necesariamente. Solo hay que ser cuidadoso, y lo he sido.

Se mantuvieron las propiedades que importan: uniformidad diferencial 4, no linealidad 112, grado algebraico 7, MixColumns MDS, y el S-box no tiene puntos fijos ni puntos fijos opuestos.

Lo que he cambiado realmente son tres características del cifrado:

1. El polinomio irreducible que define GF(2^8).
2. La constante de la transformación afín para la S-box.
3. El valor inicial de las constantes de ronda.

Para demostrar mi punto, aquí te dejo mi clave y mi bandera. Si tengo razón, no leerás nada.

**Clave:** `zYhuahvbPk9uxCMe`
**Secreto cifrado:** `591f45cae7e9c33998143ed47052af4182928ae20c64d1d8255ab34809073b7d691e2eecf04eee25c54ce4a41ba4c1f3`

---

# Fundamentos

## AES: Estructura y Key schedule

AES opera sobre bloques de 16 bytes organizados como una matriz $4x4$ de elementos llamada **estado** (*state*). Su tamaño de clave puede ser 128, 192 o 256 bits.

AES aplica 10, 12 o 14 rondas de transformaciones al estado según el tamaño de clave, donde cada una se compone de:

1. `SubBytes`: Sustitución byte por bytes a partir de una S-box
2. `ShiftRows`: Rotación de filas
3. `MixColumns`: Multiplicación por una matriz
4. `AddRoundKey`: Combinación con la clave

A excepción de la última, que no considera `MixColumns`.

Asimismo, la clave pasa por un proceso similar con sus propias transformaciones. El **Key schedule** expande la clave original para que exista una diferente para cada ronda.

La clave se organiza en **palabras** (_words_) de 4 bytes; el número de palabras de la clave ($N_k$​), es 4, 6 u 8 según si la clave mide 128, 192 o 256 bits.

1. `RotWord`: Rotación de la palabra anterior.
2. `SubWord`: Sustitución byte por byte con la S-box.
3. **XOR** con la constante `Rcon[i]`.
4. **XOR** con la palabra ($N_k$) posiciones atrás.

Estos pasos se aplican cada ($N_k$) palabras; en las demás, solo el paso 4.

## Aritmética en $GF(2^8)$

### Polinomios irreducibles en $GF(2^8)$

AES necesita operar con bytes como **elementos de un cuerpo finito** para poder sumar, multiplicar e invertir de forma algebraica. Para eso, cada byte se interpreta como un polinomio de grado $\le 7$ con coeficientes en $\mathbb{F}_2$:

$$
b_7x^7+b_6x^6+\dots+b_1x+b_0
$$

donde el bit $k$ del byte es el coeficiente de $x^k$.

La suma de dos bytes es **XOR** bit a bit, porque sumar polinomios en $\mathbb{F}_2$ equivale a sumar coeficientes módulo 2. La multiplicación es el producto de polinomios, pero **reducido módulo un polinomio irreducible** $p(x)$ de grado 8:

$$
GF(2^8)\cong\mathbb{F}_2[x]/(p(x))
$$

La irreducibilidad de $p$ es lo que garantiza que el anillo cociente sea un **cuerpo**: sin ella, existen divisores de cero y no todo elemento tiene inverso. Por eso solo los $p$ irreducibles sirven para construir el cuerpo, y por eso hay exactamente **30** polinomios irreducibles de grado 8 sobre $\mathbb{F}_2$.

AES usa $p(x)=x^8+x^4+x^3+x+1$ (`0x11B`). Los 30 polinomios definen cuerpos **isomorfos** entre sí, pero esa biyección **no es la identidad sobre los bytes**: el mismo byte representa elementos distintos según el cuerpo, y por tanto las operaciones dan resultados distintos.

> **Importante:** el polinomio irreducible no solo define la S-box. Define **todas las operaciones de $GF(2^8)$ que AES usa**, y por tanto afecta a tres componentes del algoritmo:
>
> 1. **S-box:** la inversa $x^{-1}=x^{254}$ se calcula módulo $p$. Cambiar $p$ cambia la tabla de inversas y, con ella, toda la S-box.
> 2. **MixColumns:** los coeficientes `02` y `03` son elementos del cuerpo. Multiplicar por ellos requiere reducir módulo $p$, así que la matriz de MixColumns cambia.
> 3. **Rcon:** las constantes de ronda se generan multiplicando por `02` ([xtimes](#función-xtimes)) en el mismo cuerpo. Con otro $p$, la secuencia cambia.

### Operaciones básicas

AES utiliza tres operaciones fundamentales dentro de $GF(2^8)$:

- **Suma:** XOR bit a bit. Sumar polinomios en $\mathbb{F}_2$ equivale a sumar coeficientes módulo 2, y eso es exactamente lo que hace el XOR byte a byte.
- **Multiplicación:** producto de polinomios **reducido módulo $p$**, lo cual establece una dependencia sobre este.
- **Inversa:** para $a \neq 0$, el único $b$ tal que $a\cdot b = 1$ en el cuerpo. Por el teorema de Lagrange aplicado al grupo multiplicativo (que tiene 255 elementos), $a^{255}=1$, de donde $a^{-1}=a^{254}$. Por convención se define $0^{-1}=0$, para que la S-box esté definida en los 256 bytes sin ramas condicionales.

### Función `xtimes`

`xtimes(a)` multiplica un byte por el elemento $x$ del cuerpo, que en representación binaria corresponde al byte `0x02`. Es la multiplicación más simple distinta de la identidad y sirve como **bloque base de toda la aritmética**, porque multiplicar por cualquier constante se descompone en una secuencia de `xtimes` y operaciones XOR.

$$
\text{xtimes}(a)=
\begin{cases}
a\ll 1 & \text{si el bit 7 de } a \text{ es }0\\
(a\ll 1)\oplus (p \land \text{0xFF}) & \text{si el bit 7 de } a \text{ es }1
\end{cases}
$$

El caso condicional tiene una razón algebraica: al desplazar a la izquierda, el bit 7 original se convierte en un término $x^8$, que no cabe en un byte. Para reducirlo se usa la relación $x^8 \equiv p(x) - x^8$, es decir, la parte baja del polinomio irreducible. En AES, $p(x)-x^8 = x^4+x^3+x+1 = \texttt{0x1B}$.

## Generación de la S-box

La S-box de AES se construye aplicando tres capas, en este orden, a cada byte $x$:

$$
S(x) = A\bigl(x^{-1}\bigr)\oplus c
$$

1. **Inversa en $GF(2^8)$:** $x \mapsto x^{-1}$, con la convención $0^{-1}=0$ para que esté definida en los 256 valores.
2. **Transformación afín $A$:** aplicación $\mathbb{F}_2$-lineal del byte sobre sí mismo, dada por una matriz binaria $8\times 8$ invertible.
3. **XOR con $c$:** constante de 8 bits (en AES, `0x63`).

La única capa no lineal es la inversa. $A$ y el XOR son afines sobre $\mathbb{F}_2$. La razón de ser de $A$ es romper la estructura algebraica de $x^{-1}$ pura, que de otro modo tiene puntos fijos `0` y `1` y es susceptible a ataques que explotan su simetría. Componer con una afín invertible no cambia las propiedades de seguridad de la inversa (uniformidad diferencial, no linealidad, grado algebraico), pero elimina esos casos degenerados.

### Transformación afín

En AES, $A$ es circulante. Si el byte se representa como polinomio $b(x)$ sobre $\mathbb{F}_2$:

$$
A(b) = b(x) \cdot (x^4+x^3+x^2+x+1) \bmod (x^8+1)
$$

o, equivalentemente en bits:

$$
A(b) = b \oplus \mathrm{rotl}(b,1) \oplus \mathrm{rotl}(b,2) \oplus \mathrm{rotl}(b,3) \oplus \mathrm{rotl}(b,4)
$$

donde `rotl` es rotación circular a la izquierda sobre **8 bits fijos**. $A$ opera sobre los **bits** del byte como $\mathbb{F}_2$-espacio vectorial, **no** como multiplicación en $GF(2^8)$. El polinomio $x^4+x^3+x^2+x+1$ está en $\mathbb{F}_2[x]$, no en $GF(2^8)[x]$. Esa es la razón de que la transformación afín **no dependa de $p$**.

La parte lineal $A$ por sí sola no basta. $A$ es $\mathbb{F}_2$-lineal, así que $A(0)=0$: el cero sería [punto fijo](#puntos-fijos-regulares-y-opuestos). Además, la inversa pura tiene `0` y `1` como puntos fijos, y $A$ no los elimina (toda aplicación lineal fija el cero). Para romper esa estructura se compone con una **traslación** $c$, la constante de 8 bits que se suma con XOR:

$$
S(x) = A\bigl(x^{-1}\bigr) \oplus c
$$

$c$ es lo que convierte a $A$ en una **transformación afín** (lineal más traslación). Es una biyección sobre el grupo aditivo, así que preserva las propiedades de seguridad (uniformidad diferencial, no linealidad, grado algebraico) pero reordena los 256 outputs de la S-box. En AES, se elige $c=\texttt{0x63}$.

### Puntos fijos regulares y opuestos

- **Punto fijo:** $x$ tal que $S(x)=x$.
- **Punto fijo opuesto:** $x$ tal que $S(x)=\sim x$ (complemento bit a bit).

La inversa pura tiene `0` y `1` como puntos fijos, y por eso AES elige $A$ y $c$ para eliminarlos. Para una $c$ genérica, cada $x$ tiene probabilidad $\approx 1/256$ de ser punto fijo y $\approx 1/256$ de ser punto fijo opuesto, así que el número de cada tipo se aproxima por una Poisson de media 1. La probabilidad de que no haya puntos fijos es $\approx e^{-1}\approx 37\%$.

 En la implementación de este reto, alrededor de **94** de las 256 constantes pasan ambos filtros.

## Generación de las `Rcon`

`Rcon[i]` es una constante de 4 bytes (solo el primero no nulo) que se usa en el **key schedule** cada vez que $i \bmod N_k = 0$. Su función es romper la simetría entre rondas.

En AES estándar:

$$
\text{Rcon}[i] = (x^{i-1},\ 0,\ 0,\ 0)
$$

es decir, el primer byte es $x^{i-1}$ en $GF(2^8)$. La secuencia estándar es `01, 02, 04, 08, 10, 20, 40, 80, 1B, 36`: cada valor se obtiene del anterior multiplicando por `02` ([xtimes](#función-xtimes)) en el cuerpo definido por $p=\texttt{0x11B}$.

> **Dependencia de $p$:** la secuencia se genera con `xtimes`, la cual depende del módulo. Con otro $p$, la reducción cambia, así que **la secuencia completa cambia**. Una implementación que use la tabla estándar fija falla con $p \neq \texttt{0x11B}$.

El reto introduce un valor inicial $s$ que desplaza toda la secuencia:

$$
\text{Rcon}[i] = s \cdot x^{i-1} \quad \text{en } GF(2^8) \text{ definido por } p
$$

La secuencia se genera multiplicando repetidamente por `02` a partir de $s$, usando el `xtimes` del cuerpo definido por $p$. Con $s=\texttt{0x01}$ y $p=\texttt{0x11B}$ se recupera la secuencia estándar de AES.

---

# Procedimiento

El contexto de `publicacion.txt` revela toda la información necesaria: los tres parámetros que cambian (polinomio irreducible, constante afín, valor inicial de Rcon) y las propiedades invariantes que se conservan (que descartan atajos criptoanalíticos). El trabajo del solver se reduce a implementar el AES parametrizado y enumerar el espacio de combinaciones.

## 1. Aritmética en $GF(2^8)$ parametrizada

El punto de partida es poder [multiplicar, invertir y calcular inversas](#operaciones-básicas) en $GF(2^8)$ para cualquier polinomio irreducible. En lugar de reimplementar esta aritmética desde cero, se usa **SageMath**: `GF(2**8, 'a', modulus=p)` construye el cuerpo y las operaciones `~e`, `e1 * e2`, `e ** n` actúan directamente sobre sus elementos.

El módulo [`utils.py`](./utils.py) encapsula esa dependencia y expone funciones que operan sobre bytes, no sobre elementos del cuerpo:

- `make_field(mod)`: construye el cuerpo para un `mod` dado.
- `_to_int` / `_from_int`: convierten entre elemento del cuerpo y byte. El bit `k` del byte es el coeficiente de `a^k`, lo que fija la convención de representación.
- `inv_table(mod)`: devuelve las 256 inversas (con `0^-1 = 0` por convención AES).
- `rotl8(a, n)`: rotación circular a la izquierda de un byte.
- `xtimes(b, mod)`: multiplica por el generador del cuerpo. Reemplaza el `xtime` estándar, que solo funciona con `0x11B`.

## 2. Generación de la S-box

Con `utils.inv_table` y `rotl8`, el módulo [`sbox.py`](./sbox.py) construye la S-box a partir de `(mod, atc)`:

$$
S(x) = \text{rotl8}(x^{-1}, 0) \oplus \text{rotl8}(x^{-1}, 1) \oplus \dots \oplus \text{rotl8}(x^{-1}, 4) \oplus \text{atc}
$$

donde `rotl8(x, 0) = x`. Durante la construcción se verifica que ningún `i` produzca un punto fijo (`S(i) = i`) ni un punto fijo opuesto (`S(i) = ~i`). Si aparece alguno, se lanza `FixedPointError`, que hereda de `ValueError` para que el filtro de candidatos lo capture con un único `except`.

## 3. Enumeración de polinomios irreducibles

No todo `mod` define un cuerpo: con un polinomio reducible, `GF(2^8, modulus=p)` falla y las operaciones no están definidas para todos los elementos. El módulo [`modules.py`](./modules.py) itera los 256 polinomios mónicos de grado 8 sobre $GF(2^8)$ y devuelve los **30** válidos como enteros de 9 bits.

## 4. Filtrado de constantes afines

Para cada `mod`, no toda `atc` produce un S-box aceptable. El módulo [`candidates.py`](./candidates.py) combina ambas etapas: recorre los 30 mods y, para cada uno, prueba las 256 constantes, conservando solo las que pasan el filtro de `build_sbox`. El resultado es un diccionario `{mod: [atc válidos]}`.

`find_candidates()` está decorada con `@lru_cache(maxsize=1)`: la primera llamada tarda unos milisegundos y las siguientes son instantáneas.

## 5. Modificación de AES

El algoritmo no cambia: mismas rondas, mismo `ShiftRows`, misma matriz afín, mismo `MixColumns`. Lo que cambia es que cuatro operaciones dejan de depender de constantes globales y pasan a depender de la instancia:

- `_sub_bytes` / `_inv_sub_bytes` usan `self.s_box` / `self.inv_s_box`, construidos a partir de `(mod, atc)`.
- `_mix_single_column` / `_mix_columns` usan `self._xtime`, que aplica el `mod` de la instancia.
- `_expand_key` usa `self.s_box` y `self.r_con`.
- `_build_rcon` genera la secuencia a partir de `rcon_init`.

Se parte de la implementación pura en Python de [boppreh/aes](https://github.com/boppreh/aes) y se modifican esos métodos. En [`aes.py`](./aes.py) los cambios están marcados con `[Modificado]` y `[Nuevo]`.

El constructor acepta los tres parámetros con valores por defecto que reproducen AES estándar:

```python
AES(master_key, mod=0x11B, atc=0x63, rcon_init=0x01, n_rcon=15)
```

## 6. Fuerza bruta

Con el AES parametrizado listo, [`brute_force.py`](https://./brute_force.py) recorre el espacio: 30 mods × ~94 constantes × 255 valores iniciales de Rcon. Para cada una:

1. Descifra el ciphertext con `decrypt_with(key, ciphertext, mod, atc, rcon_init)`, que aplica `decrypt_block` a cada bloque y luego `unpad`.
2. Si el padding PKCS#7 no es válido, `unpad` lanza `AssertionError` y la combinación se descarta con `continue`.
3. Si el plaintext empieza por `C3TF{`, se devuelve `(mod, atc, rcon_init, plaintext, tried)`.

La verificación de padding es un filtro barato que descarta ~255 de cada 256 combinaciones erróneas antes de llegar a la comprobación del prefijo. El prefijo `C3TF{` (5 bytes = 40 bits) es suficiente como condición de parada.

Un detalle de rendimiento importante: `AES.__init__` llama a `build_sbox` en cada instancia. Sin cacheo, la S-box se reconstruiría 255 veces por cada par `(mod, atc)`, multiplicando el coste por 255.

```python
aes.build_sbox = lru_cache(maxsize=None)(_build_sbox)
```

El parche anterior reutiliza la S-box ya construida para todos los valores de `rcon_init`, que es lo que hace viable la enumeración en minutos en lugar de días.

## 7. Resultado

La combinación que produce el ciphertext es:

```text
MOD    = 0x1A9
ATC    = 0xBE
RCON   = 0xF0
```

Y el plaintext recuperado es:

```text
C3TF{P4raN01c0_C3rT1Fic4dO_9c95a2d4}
```

El tiempo de cómputo depende de la implementación. En Python puro, con el cacheo de `build_sbox` activado, del orden de 20–30 minutos.