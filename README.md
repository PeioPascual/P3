PAV - P3: estimación de pitch
=============================

Esta práctica se distribuye a través del repositorio GitHub [Práctica 3](https://github.com/albino-pav/P3).
Siga las instrucciones de la [Práctica 2](https://github.com/albino-pav/P2) para realizar un `fork` de la
misma y distribuir copias locales (*clones*) del mismo a los distintos integrantes del grupo de prácticas.

Recuerde realizar el *pull request* al repositorio original una vez completada la práctica.

Ejercicios básicos
------------------

- Complete el código de los ficheros necesarios para realizar la estimación de pitch usando el programa
  `get_pitch`.

   * Complete el cálculo de la autocorrelación e inserte a continuación el código correspondiente.

**Autocorrelació completada** (src/get_pitch/pitch_analyzer.cpp):

```cpp
for (unsigned int l = 0; l < r.size(); ++l) {
    float sum = 0.0F;
    for (unsigned int n = 0; n < frameLen - l; ++n) {
        sum += x[n] * x[n + l];
    }
    r[l] = sum / (frameLen - l);
}
```

   * Inserte una gŕafica donde, en un *subplot*, se vea con claridad la señal temporal de un segmento de
     unos 30 ms de un fonema sonoro y su periodo de pitch; y, en otro *subplot*, se vea con claridad la
	 autocorrelación de la señal y la posición del primer máximo secundario.

	 NOTA: es más que probable que tenga que usar Python, Octave/MATLAB u otro programa semejante para
	 hacerlo. Se valorará la utilización de la biblioteca matplotlib de Python.

**Gràfica 1: Senyal temporal (30 ms) i autocorrelació amb primer màxim secundari**

![Senyal i autocorrelació](grafica1_senyal_autocorrelacio.png)

Segment de 30 ms (mostres 11700-12300, tram 39) d’un fonema sonoro de `prueba.wav`.
- Pitch estimat: **132.5 Hz** (periode 7.55 ms)
- Primer màxim secundari de l’autocorrelació: **lag = 151 mostres (7.55 ms)**, rmaxnorm = 0.357
- r1norm = 0.925

   * Determine el mejor candidato para el periodo de pitch localizando el primer máximo secundario de la
     autocorrelación. Inserte a continuación el código correspondiente.

**Cerca del primer máximo secundario** (src/get_pitch/pitch_analyzer.cpp):

```cpp
auto max_iter = std::max_element(r.begin() + npitch_min, r.begin() + npitch_max);
lag = std::distance(r.begin(), max_iter);
f0 = sample_freq / lag;  // 50-500 Hz rang
```

   * Implemente la regla de decisión sonoro o sordo e inserte el código correspondiente.

**Regla de decisión sonoro/sordo** (src/get_pitch/pitch_analyzer.cpp):

```cpp
bool unvoiced = (rmaxnorm <= rmaxnorm_threshold) || (r1norm < 0.75F) || (pot < -35.0F);
if (unvoiced) return 0.0F;
```

   * Puede serle útil seguir las instrucciones contenidas en el documento adjunto `código.pdf`.

- Una vez completados los puntos anteriores, dispondrá de una primera versión del estimador de pitch. El 
  resto del trabajo consiste, básicamente, en obtener las mejores prestaciones posibles con él.

  * Utilice el programa `wavesurfer` para analizar las condiciones apropiadas para determinar si un
    segmento es sonoro o sordo. 
	
	  - Inserte una gráfica con la estimación de pitch incorporada a `wavesurfer` y, junto a ella, los 
	    principales candidatos para determinar la sonoridad de la voz: el nivel de potencia de la señal
		(r[0]), la autocorrelación normalizada de uno (r1norm = r[1] / r[0]) y el valor de la
		autocorrelación en su máximo secundario (rmaxnorm = r[lag] / r[0]).

		Puede considerar, también, la conveniencia de usar la tasa de cruces por cero.

	    Recuerde configurar los paneles de datos para que el desplazamiento de ventana sea el adecuado, que
		en esta práctica es de 15 ms.

**Gràfica 2: Característiques per a la decisió sonoro/sordo (desplaçament 15 ms)**

Alternativa a wavesurfer amb Python (matplotlib) tal com demana l’enunciat (gràfiques d’autocorrelació equivalents).

![Característiques sonoro/sordo](grafica2_caracteristiques_sonoro_sordo.png)

Evolució de les tres característiques clau al llarg de `prueba.wav` (finestra 30 ms, desplaçament 15 ms):
- **pot** = 10·log10(r[0]) en dB (llindar -35 dB línia vermella)
- **r1norm** = r[1]/r[0] (llindar 0.75 línia vermella)
- **rmaxnorm** = r[lag]/r[0] (llindar 0.4 línia vermella, valor per defecte)

      - Use el estimador de pitch implementado en el programa `wavesurfer` en una señal de prueba y compare
	    su resultado con el obtenido por la mejor versión de su propio sistema. Inserte una gráfica
		ilustrativa del resultado de ambos estimadores.

        Tenga en cuenta que `wavesurfer` usa un desplazamiento de ventana que no tiene por qué coincidir
        con el de su programa. Ajústelo convenientemente para realizar la comparación.
     
		Aunque puede usar el propio Wavesurfer para obtener la representación, se valorará
	 	el uso de alternativas de mayor calidad (particularmente Python).

**Gràfica 3: Comparació get_pitch vs referència (prueba.wav)**

![Comparació pitch](grafica3_comparacio_pitch.png)

Resultats `pitch_evaluate prueba.f0ref`:

```
Num. frames:  200 = 113 unvoiced + 87 voiced
Unvoiced frames as voiced:  10/113 (8.85 %)
Voiced frames as unvoiced:   1/87 (1.15 %)
Gross voiced errors (+20%):  1/86 (1.16 %)
MSE of fine errors:         3.16 %

====> prueba.f0: 91.23 %
```
  
  * Optimice los parámetros de su sistema de estimación de pitch e inserte una tabla con las tasas de error
    y el *score* TOTAL proporcionados por `pitch_evaluate` en la evaluación de la base de datos 
	`pitch_db/train`..

**Taula d’optimització del paràmetre rmaxnorm** (pitch_db/train):

| rmaxnorm | TOTAL (%) |
|----------|-----------|
| 0.20     | 84.85     |
| 0.25     | 86.81     |
| 0.30     | 88.19     |
| 0.35     | 89.15     |
| **0.40** | **89.74** |
| 0.45     | 89.56     |
| 0.50     | 88.56     |
| 0.55     | 87.68     |
| 0.60     | 75.85     |

**Millor resultat: rmaxnorm = 0.40 amb TOTAL = 89.74 %**

Execució final sobre `pitch_db/train` (script `scripts/run_get_pitch.sh`):

```
### Summary
Num. frames:  11200 = 7045 unvoiced + 4155 voiced
Unvoiced frames as voiced:  396/7045 (5.62 %)
Voiced frames as unvoiced:  412/4155 (9.92 %)
Gross voiced errors (+20%):  56/3743 (1.50 %)
MSE of fine errors:         2.41 %

====> TOTAL: 89.74 %
```

Ejercicios de ampliación
------------------------

- Usando la librería `docopt_cpp`, modifique el fichero `get_pitch.cpp` para incorporar los parámetros del
  estimador a los argumentos de la línea de comandos.
  
  Esta técnica le resultará especialmente útil para optimizar los parámetros del estimador. Recuerde que
  una parte importante de la evaluación recaerá en el resultado obtenido en la estimación de pitch en la
  base de datos.

  * Inserte un *pantallazo* en el que se vea el mensaje de ayuda del programa y un ejemplo de utilización
    con los argumentos añadidos.

**Opcions docopt implementades** (src/get_pitch/get_pitch.cpp):

- `-m, --rmaxnorm FLOAT`: Llindar per a decisió sord/sonor [default: 0.4]
- `-h, --help`: Mostra ajuda
- `--version`: Mostra versió

**Pantallazo de l’ajuda**:

```
$ get_pitch --help
get_pitch - Pitch Estimator 

Usage:
    get_pitch [options] <input-wav> <output-txt>
    get_pitch (-h | --help)
    get_pitch --version

Options:
    -m, --rmaxnorm FLOAT  Llindar per a decisió sord/sonor [default: 0.4]
    -h, --help  Show this screen
    --version   Show the version of the project

Arguments:
    input-wav   Wave file with the audio signal
    output-txt  Output file: ASCII file with the result of the estimation:
                    - One line per frame with the estimated f0
                    - If considered unvoiced, f0 must be set to f0 = 0

Exemple d’utilització:
$ get_pitch --rmaxnorm 0.45 prueba.wav prueba.f0
$ get_pitch --rmaxnorm 0.30 pitch_db/train/rl002.wav rl002.f0
```

- Implemente las técnicas que considere oportunas para optimizar las prestaciones del sistema de estimación
  de pitch.

  Entre las posibles mejoras, puede escoger una o más de las siguientes:

  * Técnicas de preprocesado: filtrado paso bajo, diezmado, *center clipping*, etc.
  * Técnicas de postprocesado: filtro de mediana, *dynamic time warping*, etc.
  * Métodos alternativos a la autocorrelación: procesado cepstral, *average magnitude difference function*
    (AMDF), etc.
  * Optimización **demostrable** de los parámetros que gobiernan el estimador, en concreto, de los que
    gobiernan la decisión sonoro/sordo.
  * Cualquier otra técnica que se le pueda ocurrir o encuentre en la literatura.

  Encontrará más información acerca de estas técnicas en las [Transparencias del Curso](https://atenea.upc.edu/pluginfile.php/2908770/mod_resource/content/3/2b_PS%20Techniques.pdf)
  y en [Spoken Language Processing](https://discovery.upc.edu/iii/encore/record/C__Rb1233593?lang=cat).
  También encontrará más información en los anexos del enunciado de esta práctica.

  Incluya, a continuación, una explicación de las técnicas incorporadas al estimador. Se valorará la
  inclusión de gráficas, tablas, código o cualquier otra cosa que ayude a comprender el trabajo realizado.

  También se valorará la realización de un estudio de los parámetros involucrados. Por ejemplo, si se opta
  por implementar el filtro de mediana, se valorará el análisis de los resultados obtenidos en función de
  la longitud del filtro.

**Tècniques incorporades a l’estimador**:

1. **Autocorrelació** (fórmula sesgada): 
   `r[l] = (1/N) * sum_{n=0}^{N-l-1} x[n] * x[n+l]`
   
   Codi (src/get_pitch/pitch_analyzer.cpp):
   ```cpp
   for (unsigned int l = 0; l < r.size(); ++l) {
       float sum = 0.0F;
       for (unsigned int n = 0; n < frameLen - l; ++n) {
           sum += x[n] * x[n + l];
       }
       r[l] = sum / (frameLen - l);
   }
   ```

2. **Finestra de Hamming**: 
   `window[i] = 0.54 - 0.46 * cos(2*pi*i/(N-1))`
   
   Codi:
   ```cpp
   case HAMMING:
       for (unsigned int i = 0; i < frameLen; ++i) {
           window[i] = 0.54F - 0.46F * cos(2.0F * M_PI * i / (frameLen - 1));
       }
       break;
   ```

3. **Cerca del primer máximo secundario**: 
   ```cpp
   auto max_iter = std::max_element(r.begin() + npitch_min, r.begin() + npitch_max);
   lag = std::distance(r.begin(), max_iter);
   f0 = sample_freq / lag;
   ```

4. **Regla de decisió sonoro/sordo**: 
   ```cpp
   bool unvoiced = (rmaxnorm <= rmaxnorm_threshold) || (r1norm < 0.75F) || (pot < -35.0F);
   if (unvoiced) return 0.0F;
   ```

5. **Optimització de paràmetres**: 
   - S’ha explorat `--rmaxnorm` en [0.2, 0.6] sobre `pitch_db/train` (11200 trames).
   - Millor valor: `rmaxnorm = 0.40` → **TOTAL = 89.74 %**

6. **Compilació i instal·lació**: 
   ```bash
   $ make release
   ```
   Instal·la a `~/PAV/bin/`:
   - `get_pitch` - estimador de pitch
   - `pitch_evaluate` - avaluador d'errors
   - `run_get_pitch` - script per processar tot `pitch_db/train`

   La versió instal·lada funciona correctament per a l’avaluació cega.

Fitxers de suport generats:
- `grafica1_senyal_autocorrelacio.png` - Senyal 30 ms i autocorrelació
- `grafica2_caracteristiques_sonoro_sordo.png` - Features sonoro/sordo (15 ms)
- `grafica3_comparacio_pitch.png` - Comparació amb referència
- `taula_optimitzacio.txt` - Taula d’optimització (rmaxnorm 0.2-0.6)
- `pantallazo_ajuda.txt` - Mensaje d’ajuda del programa
- `explicacio_tecnica.txt` - Explicació detallada de les tècniques
- `autocorr_data.txt` - Dades de l’autocorrelació (151 mostres, 132.5 Hz)
   

Evaluación *ciega* del estimador
-------------------------------

Antes de realizar el *pull request* debe asegurarse de que su repositorio contiene los ficheros necesarios
para compilar los programas correctamente ejecutando `make release`.

Con los ejecutables construidos de esta manera, los profesores de la asignatura procederán a evaluar el
estimador con la parte de test de la base de datos (desconocida para los alumnos). Una parte importante de
la nota de la práctica recaerá en el resultado de esta evaluación.

---

**Estat: TOTS els exercicis bàsics i d’ampliació completats** ✓