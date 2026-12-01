#include <stdio.h>
#include <string.h>

#define ALLOWED_LEN 65

/* Caracteres sobre los que se aplican los cifrados (65) */
static const char ALLOWED[] =
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "abcdefghijklmnopqrstuvwxyz"
    "0123456789"
    "_{}";

/* Tablas de sustitución para el S-Box (256 entradas) */
static unsigned char sbox_enc[256];
static unsigned char sbox_dec[256];

/* ---------- Generador pseudoaleatorio simple (LCG) ---------- */
static unsigned int rng_state = 123456789u; /* semilla por defecto */

/* Función auxiliar: devuelve un entero pseudoaleatorio [0..RAND_MAX) */
static unsigned int my_rand(void)
{
  /* Parámetros de un LCG (mínimos y clásicos) */
  rng_state = 1103515245u * rng_state + 12345u;
  return rng_state & 0x7fffffffu; /* acotar a 31 bits */
}

void sbox_init(void);
void sbox_encrypt(char *texto);
void sbox_decrypt(char *texto);
void atbash_transform(char *texto);
void writef(const char *nombre, const char *texto);

int main()
{
  char flag[] = "HL4{n0_N3c351t45_3NT3nD3r_50L0_3j3Cut4R}";

  sbox_init();

  sbox_encrypt(flag);
  sbox_encrypt(flag);
  atbash_transform(flag);
  sbox_encrypt(flag);
  atbash_transform(flag);

  printf("Mensaje encriptado: %s\n", flag);
  writef("FLAG.txt.encrypted", (const char *) flag);

  atbash_transform(flag);
  sbox_decrypt(flag);
  atbash_transform(flag);
  sbox_decrypt(flag);
  sbox_decrypt(flag);

  printf("Mensaje desencriptado: %s\n", flag);

  return 0;
}

/* ---------- Funciones del S-Box ---------- */

/* Inicializa las tablas con una permutación aleatoria de ALLOWED */
void sbox_init(void)
{
  int i, j, n = ALLOWED_LEN;
  char shuffled[ALLOWED_LEN];

  /* Copia los caracteres permitidos */
  for (i = 0; i < n; i++)
    shuffled[i] = ALLOWED[i];

  /* Mezcla de Fisher-Yates usando nuestro generador */
  for (i = n - 1; i > 0; i--)
  {
    j = my_rand() % (i + 1);
    char tmp = shuffled[i];
    shuffled[i] = shuffled[j];
    shuffled[j] = tmp;
  }

  /* Reinicia las tablas a la identidad */
  for (i = 0; i < 256; i++)
  {
    sbox_enc[i] = 0u;
    sbox_dec[i] = 0u;
  }

  /* Establece los mapeos solo para los 65 caracteres */
  for (i = 0; i < n; i++)
  {
    unsigned char original = (unsigned char)ALLOWED[i];
    unsigned char sustituto = (unsigned char)shuffled[i];
    sbox_enc[original] = sustituto;
    sbox_dec[sustituto] = original;
  }
}

/* Cifra una cadena in-place usando el S-Box */
void sbox_encrypt(char *texto)
{
  for (int i = 0; texto[i] != '\0'; i++)
    texto[i] = (char) sbox_enc[(unsigned char) texto[i]];
}

/* Descifra una cadena in-place usando el S-Box inverso */
void sbox_decrypt(char *texto)
{
  for (int i = 0; texto[i] != '\0'; i++)
    texto[i] = (char) sbox_dec[(unsigned char) texto[i]];
}

/* ---------- Transformación Atbash ---------- */

/* Cifra/descifra con Atbash sobre el mismo alfabeto (es su propio inverso) */
void atbash_transform(char *texto)
{
  for (int i = 0; texto[i] != '\0'; i++)
  {
    unsigned char c = (unsigned char) texto[i];
    /* Busca si c pertenece al conjunto ALLOWED */
    const char *pos = NULL;
    for (int j = 0; j < ALLOWED_LEN; j++)
    {
      if (ALLOWED[j] == c)
      {
        pos = &ALLOWED[j];
        break;
      }
    }
    if (pos != NULL)
    {
      int idx = (int)(pos - ALLOWED);
      texto[i] = ALLOWED[ALLOWED_LEN - 1 - idx]; /* espejo */
    }
  }
}

/* ---------- Escritura en archivo ---------- */

void writef(const char *nombre_archivo, const char *texto)
{
  FILE *f = fopen(nombre_archivo, "w");
  if (f == NULL)
  {
    printf("Error al abrir el archivo '%s'\n", nombre_archivo);
    return;
  }
  fprintf(f, "%s", texto);
  fclose(f);
  printf("Cadena guardada en '%s'\n", nombre_archivo);
}
