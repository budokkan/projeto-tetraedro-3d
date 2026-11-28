"""Renderiza a animação acadêmica de um tetraedro com tema Zelda.

Dependências: NumPy, Pillow e FFmpeg. Execute ``python src/tetraedro_zelda.py``
na raiz do projeto para gerar ``output/tetraedro_zelda.mp4``.
"""

import math
import subprocess
from pathlib import Path
from typing import Sequence

import numpy as np
from PIL import Image, ImageDraw


# Especificações do enunciado: 15 s × 30 quadros/s = 450 quadros.
W, H, FPS = 800, 640, 30
DURACAO = 15
TOTAL_QUADROS = FPS * DURACAO

# Os quatro vértices exigidos formam um tetraedro regular? Não: a geometria é
# mantida exatamente como especificada, sem transformá-la em uma pirâmide.
VERTICES = np.array(
    [[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=float
)
CENTRO = VERTICES.mean(axis=0)

# Cada tripla descreve uma face. A ordem dos vértices foi escolhida para que
# o produto vetorial aponte para fora do sólido.
FACES = [(0, 2, 1), (0, 1, 3), (0, 3, 2), (1, 2, 3)]
CORES = [(190, 38, 48), (30, 73, 157), (35, 137, 79), (35, 35, 40)]
OURO = (245, 196, 74)

# RAIO indica a propagação da luz. Portanto, o vetor da superfície para a
# fonte luminosa é L = -RAIO. A câmera ortográfica observa do semieixo +Z.
RAIO = np.array([1.0, 0.0, 0.0])
CAMERA = np.array([0.0, 0.0, 1.0])
ESCALA = 365
AA = 2  # supersampling: desenha em dobro e reduz para suavizar as arestas.

def normal_unitaria(a: Sequence[float], b: Sequence[float], c: Sequence[float]):
    """Calcula a normal unitária de um triângulo ou retorna ``None``.

    O produto vetorial ``(b-a) × (c-a)`` é perpendicular ao plano. Se os
    pontos forem colineares ou coincidentes, sua magnitude será zero (ou
    numericamente desprezível), e não existe uma normal definida.
    """
    u = np.asarray(b, dtype=float) - a
    v = np.asarray(c, dtype=float) - a
    n = np.cross(u, v)
    comprimento = np.linalg.norm(n)
    escala = np.linalg.norm(u) * np.linalg.norm(v)
    if comprimento <= 1e-12 * max(escala, 1e-300):
        return None
    return n / comprimento


def rotacao(eixo: int, angulo: float) -> np.ndarray:
    """Matriz de rotação cartesiana para X (0), Y (1) ou Z (2), em radianos."""
    c, s = math.cos(angulo), math.sin(angulo)
    if eixo == 0:
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], dtype=float)
    if eixo == 1:
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], dtype=float)
    if eixo == 2:
        return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], dtype=float)
    raise ValueError("O eixo deve ser 0 (X), 1 (Y) ou 2 (Z).")


# Uma pose fixa deixa as quatro faces mais fáceis de identificar no início.
POSE_INICIAL = rotacao(1, math.radians(32)) @ rotacao(0, math.radians(-24))


def pontos_no_quadro(i: int) -> np.ndarray:
    """Retorna os vértices transformados para o quadro ``i`` (0 a 449).

    Cada bloco de cinco segundos percorre um eixo completo. O centroide é
    subtraído antes de girar e somado implicitamente na projeção centrada.
    """
    if not 0 <= i < TOTAL_QUADROS:
        raise ValueError(f"O índice do quadro deve estar entre 0 e {TOTAL_QUADROS - 1}.")
    eixo = min(i // (FPS * 5), 2)
    angulo = 2 * math.pi * (i - FPS * 5 * eixo) / (FPS * 5)
    matriz = rotacao(eixo, angulo) @ POSE_INICIAL
    return (VERTICES - CENTRO) @ matriz.T


def projetar(p: Sequence[float]) -> tuple[float, float]:
    """Projeção ortográfica: X horizontal, Y vertical e Z como profundidade."""
    return W / 2 + ESCALA * p[0], H / 2 - ESCALA * p[1]


def iluminar(cor: Sequence[int], n: np.ndarray) -> tuple[int, int, int]:
    """Combina luz ambiente, difusa de Lambert e brilho especular de Phong."""
    L = -RAIO
    difusa = max(0.0, float(n @ L))
    refletido = 2 * (n @ L) * n - L
    especular = max(0.0, float(refletido @ CAMERA)) ** 22 if difusa > 0 else 0.0
    rgb = np.asarray(cor) * (0.34 + 0.66 * difusa) + 95 * especular
    return tuple(np.clip(rgb, 0, 255).astype(int))


def quadro(i: int) -> Image.Image:
    """Desenha um quadro e seus símbolos como polígonos presos às faces."""
    pontos = pontos_no_quadro(i)
    img = Image.new("RGB", (W * AA, H * AA), (19, 25, 37))
    desenho = ImageDraw.Draw(img)

    def poligono(pontos_3d, cor):
        desenho.polygon(
            [tuple(AA * valor for valor in projetar(p)) for p in pontos_3d],
            fill=cor,
        )

    visiveis = []
    for face, cor in zip(FACES, CORES):
        p = pontos[list(face)]
        normal = normal_unitaria(*p)
        # Culling: para uma câmera em +Z, só desenha faces voltadas a +Z.
        if normal is not None and normal @ CAMERA > 1e-10:
            visiveis.append((p[:, 2].mean(), p, normal, cor))

    # O tetraedro é convexo: desenhar do mais distante ao mais próximo dá a
    # ordem do pintor e oculta as faces que ficam atrás das faces visíveis.
    for _, p, normal, cor in sorted(visiveis, key=lambda face: face[0]):
        poligono(p, iluminar(cor, normal))
        a, b, c = p

        # Coordenadas locais (x,y) do triângulo são convertidas em combinação
        # baricêntrica de a,b,c; assim cada ornamento permanece na superfície.
        def local(x, y):
            return a * (1 - y) + b * (y / 2 + 0.5 - x) + c * (y / 2 + x - 0.5)

        def forma(coordenadas, tinta=OURO):
            poligono([local(x, y) for x, y in coordenadas], iluminar(tinta, normal))

        def disco(x, y, raio, tinta=OURO):
            forma(
                [
                    (x + raio * math.cos(k * math.tau / 48),
                     y + raio * math.sin(k * math.tau / 48))
                    for k in range(48)
                ],
                tinta,
            )

        def triangulo(x, y, raio):
            forma([(x, y - raio), (x - raio * 0.87, y + raio * 0.5),
                   (x + raio * 0.87, y + raio * 0.5)])

        # Três marcas triangulares são detalhes comuns às faces coloridas.
        for x, y in [(0.5, 0.19), (0.14, 0.91), (0.86, 0.91)]:
            triangulo(x, y, 0.06)

        indice = CORES.index(cor)
        if indice == 0:  # face vermelha: ondas douradas.
            for j in range(3):
                faixa = [
                    (0.31 + k * 0.0038,
                     0.46 + j * 0.10 + 0.038 * math.sin(k * math.tau / 100) + delta)
                    for delta, intervalo in [(-0.018, range(101)), (0.018, range(100, -1, -1))]
                    for k in intervalo
                ]
                forma(faixa)
            disco(0.66, 0.39, 0.043)
            disco(0.34, 0.76, 0.043)
        elif indice == 1:  # face azul: três anéis dourados.
            for x, y in [(0.5, 0.43), (0.36, 0.71), (0.64, 0.71)]:
                disco(x, y, 0.10)
                disco(x, y, 0.065, cor)
            triangulo(0.5, 0.65, 0.05)
        elif indice == 2:  # face verde: crescente formado por discos sobrepostos.
            disco(0.54, 0.64, 0.19)
            disco(0.47, 0.64, 0.15, cor)
            disco(0.43, 0.64, 0.075)
        else:  # face preta: Triforce e asas geométricas estilizadas.
            for x, y in [(0.5, 0.44), (0.445, 0.535), (0.555, 0.535)]:
                triangulo(x, y, 0.06)
            for sinal in [-1, 1]:
                for j in range(3):
                    forma([
                        (0.5 + sinal * x, y)
                        for x, y in [
                            (0.075, 0.58 + j * 0.07),
                            (0.25 - j * 0.035, 0.55 + j * 0.105),
                            (0.22 - j * 0.035, 0.60 + j * 0.105),
                            (0.085, 0.62 + j * 0.07),
                        ]
                    ])
            forma([(0.5, 0.59), (0.46, 0.69), (0.5, 0.85), (0.54, 0.69)])

        contorno = [tuple(AA * valor for valor in projetar(v)) for v in p]
        desenho.line(contorno + [contorno[0]], fill=iluminar(OURO, normal), width=4 * AA)

    return img.resize((W, H), Image.Resampling.LANCZOS)


def renderizar_video(destino: Path | None = None) -> Path:
    """Renderiza 450 quadros RGB e os codifica em MP4 usando FFmpeg."""
    raiz = Path(__file__).resolve().parents[1]
    saida = destino or raiz / "output" / "tetraedro_zelda.mp4"
    saida.parent.mkdir(parents=True, exist_ok=True)
    comando = [
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264",
        "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags",
        "+faststart", str(saida),
    ]
    with subprocess.Popen(comando, stdin=subprocess.PIPE) as processo:
        assert processo.stdin is not None
        for i in range(TOTAL_QUADROS):
            processo.stdin.write(quadro(i).tobytes())
        processo.stdin.close()
        if processo.wait() != 0:
            raise RuntimeError("Falha na codificação do vídeo pelo FFmpeg.")
    return saida


def main() -> None:
    # Checagens rápidas que também são cobertas com mais detalhe em tests/.
    assert normal_unitaria([0, 0, 0], [1, 0, 0], [2, 0, 0]) is None
    assert np.allclose(normal_unitaria([0, 0, 0], [1, 0, 0], [0, 1, 0]), [0, 0, 1])
    print(f"Vídeo salvo em {renderizar_video()}")


if __name__ == "__main__":
    main()
