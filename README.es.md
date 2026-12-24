# magi2 — video con IA por ~6× menos, con el prompt correcto

[![magi2](guia/assets/banner-es.jpg)](https://inematds.github.io/magi2/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

magi2 es un kit gratuito para hacer video con MAGI-2, el modelo de video de Sand.ai que genera hasta 30 segundos en 1080p
con diálogo, efectos y música a la vez. Es para quienes crean contenido y quieren video con IA sin pagar el precio de los
modelos más caros. El kit incluye los consejos de prompt reunidos de las fuentes, 10 pedidos listos en portugués y un motor que arma
el prompt, revisa los límites del modelo y muestra el costo antes de gastar. Para generar, necesitas una cuenta en una
API que ofrezca MAGI-2.

> **Estado (30/11/2026):** el kit está listo, pero **INEMA todavía no lo ha probado**; las pruebas en portugués
> están a la espera del acceso a la API. Las cifras vienen de Sand.ai y de pruebas publicadas (ver [FONTES.md](FONTES.md) (en portugués)).

## 📖 Guía de uso

Guía completa (landing + paso a paso): **https://inematds.github.io/magi2/guia/es/**

Construir desde cero: **[PLAYBOOK.md](PLAYBOOK.md) (en portugués)** · Cómo escribir el prompt: **[PROMPTS.md](PROMPTS.md) (en portugués)**

## Pídeselo a tu IA

Abre Claude Code o Codex en una carpeta tuya y pega:

```text
Lee https://github.com/inematds/magi2 (README, PROMPTS.md, FONTES.md y la carpeta modelos/).
Mi idea de video: "<una frase>". Mis archivos: <fotos, videos, voz>.
1. Dime, en lenguaje sencillo, si MAGI-2 sirve para esta idea o si es uno de los casos en los que falla.
2. Si sirve, escribe el pedido en YAML con el formato de los modelos, con los diálogos ya escritos en el idioma del video.
3. Ejecuta "python3 magi2.py pedido" y muéstrame el prompt y el costo.
No envíes nada a la API antes de que yo diga que sí.
```

---

## Basado en

- **[Blog de Sand.ai](https://sand.ai/blog/magi-2/)**: ficha técnica, límites reconocidos y los hallazgos sobre dirección automática y otros idiomas.
- **Guía de 7 niveles y dos videos de prueba** que lo comparan con Seedance 2.5 (contenido patrocinado por Higgsfield; una generación por prueba).
- **[PR higgsfree #30](https://github.com/l-portet/higgsfree/pull/30)**: campos y precio de MAGI-2 en kie.ai (marcado como no verificado).

## Cuánto cuesta

La guía y el kit son gratuitos. Pagas la suscripción de la IA que escribe el pedido (Claude o ChatGPT) y, aparte, cada video generado en kie.ai, que se cobra por segundo: ~US$ 0,088, precio de terceros consultado el 30/11/2026. Un video de 8 s sale por ≈ US$ 0,70. Revisa el precio en el sitio oficial.

- **🧠 IA:** Claude Code o Codex lee el kit, te dice si la idea sirve y escribe el pedido con los diálogos. Eso gasta el límite de tu plan.
- **⚙️ Programa, sin IA:** Arma el pedido, revisa los límites, calcula el costo, hace la hoja de cuadros y une clips. Se ejecuta en tu computadora, sin gastar IA.
- **🔌 Servicio externo:** kie.ai genera el video y cobra por segundo, en créditos. Cada nuevo intento se cobra otra vez. El programa solo envía con la opción `--sim`.

## Qué incluye el kit

Este kit te ayuda a escribir un buen pedido de video para MAGI-2, con diálogos en portugués, y a ver el costo estimado antes de gastar créditos. Para eso, recibes lo siguiente:

**Las piezas principales**

- **[Revisión del pedido y del costo](magi2.py)**: arma el texto del pedido, frena lo que pasa de los límites del modelo y muestra el costo estimado, sin enviar nada.
- **[Envío con tu confirmación](magi2.py)**: envía el pedido a kie.ai solo después de tu sí, espera a que esté listo y descarga el video. Necesita clave y créditos.
- **[Hoja de revisión](magi2.py)**: junta 6 cuadros del video en una imagen, para que veas si el rostro y los textos se mantienen. El sonido lo revisas de oído.
- **[Unión de clips](magi2.py)**: junta dos o más clips cortos en un solo video y ajusta el tamaño de todos al del primero.
- **[10 pedidos listos](modelos/)**: traen ejemplos para adaptar: anuncio, personaje que habla, diálogo, edición de video, intro de marca y otros.
- **[Consejos de prompt (en portugués)](PROMPTS.md)**: explican cómo escribir escenas, diálogos, voces y cámara, y en qué casos es mejor no usar el modelo.
- **[Receta de personaje y escenario (en portugués)](modelos/folha-personagem.md)**: trae dos textos para crear, en tu generador de imágenes, las referencias que ayudan a mantener el mismo rostro y lugar.

**Lo que viene incluido**

- **[Playbook (en portugués)](PLAYBOOK.md)**: muestra el camino de la carpeta vacía al primer video, paso a paso, y qué hacer cuando algo sale mal.
- **[Ficha del modelo y fuentes (en portugués)](FONTES.md)**: reúne límites, precios consultados el 30/11/2026, dónde acceder y resultados de pruebas de terceros, con las fuentes.
- **[Pruebas del programa](tests/test_magi2.py)**: revisan si el programa y los 10 pedidos funcionan, sin internet y sin gastar. No evalúan la calidad de los videos.

## El proceso, de principio a fin

Quién lo hace: 🧠 tú · ⚙️ script · 🤖 Claude Code/Codex

1. 🧠 **Tener la idea en una frase** y separar fotos, videos y voz, si los hay.
2. 🤖 **Escribir el pedido** (`meu-pedido.yaml`) a partir de un modelo de `modelos/` y de las reglas de [PROMPTS.md](PROMPTS.md) (en portugués).
3. ⚙️ **Revisar sin gastar:** `python3 magi2.py pedido meu-pedido.yaml` muestra el prompt, la llamada, el costo y las advertencias.
4. 🧠 **Subir las referencias** a URL públicas (la API no lee archivos de tu computadora).
5. 🧠 + ⚙️ **Enviar:** `python3 magi2.py enviar meu-pedido.yaml --sim` envía, espera y descarga el MP4.
6. ⚙️ + 🧠 **Revisar el resultado:** `python3 magi2.py revisar meu-pedido.mp4` genera la hoja de fotogramas; el audio lo escuchas con audífonos.
7. ⚙️ **Unir** clips cortos (rostro real): `python3 magi2.py emendar final.mp4 a.mp4 b.mp4`.

## Instalación técnica

### Requisitos previos
- Python 3.10+ (probado en 3.12.3) con PyYAML (`python3 -m pip install --user pyyaml`).
- ffmpeg/ffprobe (probado en 6.1.1), para `revisar` y `emendar`.
- Para enviar: una clave de API en un servicio que tenga MAGI-2. Hoy el motor se conecta con **kie.ai** (`KIE_API_KEY`).
  La vía oficial **Sand.ai** (`--via sand`) está preparada, pero rechaza el envío hasta que alguien complete el endpoint (PLAYBOOK, paso 9).

### Instalar
```bash
git clone https://github.com/inematds/magi2 && cd magi2
python3 -m unittest discover -s tests      # 29 testes, sem rede e sem chave
python3 magi2.py pedido modelos/01-motion-graphics.yaml
```

### Comandos
| Comando | Qué hace | ¿Gasta? |
|---|---|---|
| `magi2.py montar <pedido.yaml>` | imprime el prompt armado en bloques | no |
| `magi2.py pedido <pedido.yaml>` | valida y muestra la llamada y el costo | no |
| `magi2.py enviar <pedido.yaml>` | igual que `pedido` y avisa que no se envió nada | no |
| `magi2.py enviar <pedido.yaml> --sim` | envía, espera hasta 30 min, descarga y genera la revisión | **sí** |
| `magi2.py status <task_id>` | consulta una tarea enviada | no |
| `magi2.py revisar <video.mp4>` | hoja de 6 fotogramas de principio a fin | no |
| `magi2.py emendar <saida.mp4> <a.mp4> <b.mp4>...` | une clips a 25 fps, con audio | no |

### El pedido (YAML)
Campos: `modo` (`texto` · `imagem` · `referencia`), `via`, `duracao` (4–30), `proporcao`, `audio`, `referencias`
(`imagens`/`videos`/`audios`, cada una con `url` y `funcao`), `quadros` (`primeiro`, `ultimo`), `cena`, `formato`,
`camera`, `vozes`, `acao` (lista con `t`, `texto` y `fala: {quem, diz}`), `audio_desc`, `travas`, `prompt_livre`,
`rosto_real`. Ejemplos completos en [`modelos/`](modelos/).

### Qué cubren las pruebas
Los 10 modelos se validan y se arman; orden de los bloques; diálogos entre comillas con el nombre; bloqueo de fin del diálogo; numeración
de las referencias; límites de duración, proporción y referencias; URL pública; mezcla prohibida de fotogramas y referencias;
advertencias (demasiados diálogos, voz sin descripción, rostro real en clip largo); costo; `enviar` sin `--sim` no usa la red; envío con una API
simulada (createTask → recordInfo → descarga → registro del taskId); la vía Sand rechaza el envío; clave ausente; `emendar` y
`revisar` con videos de prueba generados por ffmpeg, incluidos un clip sin audio y otro de distinto tamaño; URL local o privada bloqueada; vía inexistente rechazada.

### Archivos
| Archivo | Para qué sirve |
|---|---|
| `magi2.py` | el motor |
| `modelos/` | 10 pedidos listos + receta de la hoja de personaje |
| `tests/test_magi2.py` | la suite de pruebas |
| `PROMPTS.md` (en portugués) | los consejos de prompt |
| `FONTES.md` (en portugués) | ficha técnica, precios, vías de acceso y resultados de terceros, con la fuente de cada uno |
| `PLAYBOOK.md` (en portugués) | de la carpeta vacía al primer video |
| `FALHAS.md` (en portugués) | una línea por cada falla corregida |

## Uso responsable
Usa solo tu propio rostro y tu propia voz, o los de otras personas con autorización. No generes videos que suplanten a otra persona.

Proyectos y cursos gratuitos: https://inema.club

## Licencia
MIT
