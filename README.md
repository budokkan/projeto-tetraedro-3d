# Tetraedro 3D — identidade visual inspirada em Zelda

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-vetores-013243?logo=numpy)
![Pillow](https://img.shields.io/badge/Pillow-renderização-8CAAE6)
![FFmpeg](https://img.shields.io/badge/FFmpeg-vídeo-007808?logo=ffmpeg&logoColor=white)
[![Release v1.0.0](https://img.shields.io/badge/Release-v1.0.0-brightgreen)](https://github.com/budokkan/projeto-tetraedro-3d/releases/tag/v1.0.0)

Projeto acadêmico da disciplina **Computação Gráfica e Animação**, do curso de Engenharia de Software da Universidade do Distrito Federal (UnDF). O programa constrói, ilumina e anima um tetraedro em Python e exporta um vídeo MP4.

> A identidade visual é inspirada em *The Legend of Zelda*. Este é um projeto acadêmico independente e não oficial, sem vínculo com Nintendo ou com os titulares da franquia.

## Apresentação

![Prévia da animação do tetraedro](assets/preview.png)

[Assistir ao vídeo final (MP4)](output/tetraedro_zelda.mp4)

## Objetivo

Demonstrar vetores normais, transformações rígidas, projeção ortográfica, visibilidade de faces e iluminação por meio de uma animação 3D produzida quadro a quadro.

## Requisitos acadêmicos

- Normal unitária de um triângulo a partir de três pontos tridimensionais, com fail-safe para degeneração.
- Eixos cartesianos X horizontal, Y vertical e Z como profundidade.
- Vértices A=(0,0,0), B=(1,0,0), C=(0,1,0), D=(0,0,1), preservados como tetraedro.
- Uma cor base por face e direção de propagação luminosa (1,0,0).
- Iluminação calculada com as normais das faces.
- Vídeo MP4 de 15 segundos, 800 × 640 pixels, 30 FPS e 450 quadros.
- Uma volta completa em X (0–5 s), Y (5–10 s) e Z (10–15 s).
- Símbolos não uniformes, iluminados e desenhados no plano das faces.
- Enquadramento verificado ao longo dos 450 quadros.

## Identidade visual

As faces vermelha, azul, verde e preta recebem, respectivamente, ondas, três anéis, uma lua crescente e uma Triforce com asas estilizadas. Todas têm contorno dourado sobre fundo escuro. Os símbolos são definidos em coordenadas baricêntricas locais, para acompanharem a rotação da face e receberem sua iluminação.

## Tecnologias

| Tecnologia | Uso |
| --- | --- |
| Python | Geometria, animação e integração do renderizador |
| NumPy | Vetores, produto vetorial e matrizes |
| Pillow | Desenho dos quadros e antialiasing |
| FFmpeg | Codificação de vídeo H.264 em contêiner MP4 |
| FFprobe | Inspeção técnica do arquivo de vídeo |

## Estrutura

```text
projeto-tetraedro-3d/
├── src/tetraedro_zelda.py
├── output/tetraedro_zelda.mp4
├── assets/preview.png
├── docs/
│   ├── enunciado.md
│   ├── fundamentacao-matematica.md
│   └── relatorio-validacao.md
├── tests/test_tetraedro.py
├── requirements.txt
├── .gitignore
└── README.md
```

O renderizador e o vídeo ficam em `src/` e `output/`, separados de documentação, testes e imagem de apresentação. FFmpeg é uma dependência de sistema, por isso não aparece em `requirements.txt`.

## Fundamentos matemáticos

### Produto vetorial e normal unitária

Para os pontos $A,B,C$, definimos $u=B-A$ e $v=C-A$. A normal unitária do triângulo é

$$
\hat{n}=\frac{u\times v}{\|u\times v\|}.
$$

Se os pontos forem colineares ou coincidentes, o produto vetorial não define direção. A função `normal_unitaria` detecta o caso degenerado por uma tolerância relativa e retorna `None`.

### Matrizes de rotação

As rotações são rígidas e aplicadas ao redor do centroide do tetraedro. Para ângulo \(\theta\):

$$
R_x=\begin{bmatrix}1&0&0\\0&\cos\theta&-\sin\theta\\0&\sin\theta&\cos\theta\end{bmatrix},\quad
R_y=\begin{bmatrix}\cos\theta&0&\sin\theta\\0&1&0\\-\sin\theta&0&\cos\theta\end{bmatrix},\quad
R_z=\begin{bmatrix}\cos\theta&-\sin\theta&0\\\sin\theta&\cos\theta&0\\0&0&1\end{bmatrix}.
$$

Cada matriz é ortogonal e preserva distâncias. O centroide é subtraído antes da transformação, mantendo a rotação no lugar.

### Modelo de iluminação

A direção de propagação do raio é \(r=(1,0,0)\), então a direção da superfície para a fonte é \(L=-r\). A cor combina ambiente, difusão Lambert e um realce especular de Phong:

$$
C=0.34C_{base}+0.66C_{base}\max(0,\hat{n}\cdot L)+95\max(0,V\cdot R)^{22},\quad R=2(\hat{n}\cdot L)\hat{n}-L.
$$

O termo especular só é considerado quando a face recebe luz difusa. A normal usada está normalizada.

### Projeção tridimensional

A projeção é ortográfica, com câmera no semieixo \(+Z\):

$$
x_{tela}=400+365x,\qquad y_{tela}=320-365y.
$$

As faces traseiras são descartadas pela orientação de suas normais; as faces visíveis são ordenadas pela profundidade média para o desenho.

## Instalação e execução

### Linux

```bash
sudo apt update
sudo apt install python3 python3-venv ffmpeg
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/tetraedro_zelda.py
```

### Windows (PowerShell)

Instale Python 3.10 ou superior e FFmpeg (incluindo `ffprobe`) e disponibilize ambos no `PATH`. Em seguida:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py src/tetraedro_zelda.py
```

O vídeo é salvo em `output/tetraedro_zelda.mp4`.

## Testes e validação do vídeo

Execute a suíte padrão da biblioteca `unittest`:

```bash
python -m unittest discover -s tests -v
```

Inspecione o contêiner, a resolução, a taxa de quadros, a duração e a contagem de quadros:

```bash
ffprobe -v error -select_streams v:0 \
  -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames \
  -show_entries format=format_name,duration -of default=noprint_wrappers=1 \
  output/tetraedro_zelda.mp4
```

Os resultados realmente obtidos no ambiente de validação são registrados em [`docs/relatorio-validacao.md`](docs/relatorio-validacao.md). A prévia em `assets/preview.png` é um quadro extraído da animação.

## Checklist acadêmico

- [x] Normal unitária e tratamento de triângulos degenerados.
- [x] Eixos X, Y e Z e vértices definidos no enunciado.
- [x] Quatro faces com cores distintas e luz na direção indicada.
- [x] Rotações de 360° em cada eixo, em blocos de cinco segundos.
- [x] Duração, dimensões, FPS e quantidade de quadros especificados.
- [x] Ornamentos não uniformes com cor e iluminação da face.
- [x] Testes automatizados para matemática, geometria e enquadramento.
- [x] Validação do arquivo final com FFprobe e inspeção visual de quadros.

## Créditos

**Autor:** João Pedro Silva dos Santos. Trabalho acadêmico da Universidade do Distrito Federal (UnDF). A marca e os elementos de Zelda são usados apenas como inspiração visual não oficial.
