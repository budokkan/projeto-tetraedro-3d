"""Testes geométricos e de enquadramento do renderizador."""

import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import tetraedro_zelda as tetraedro  # noqa: E402


class TesteNormal(unittest.TestCase):
    def test_normal_de_um_triangulo_no_plano_xy(self):
        n = tetraedro.normal_unitaria([0, 0, 0], [1, 0, 0], [0, 1, 0])
        np.testing.assert_allclose(n, [0, 0, 1])

    def test_normal_tem_comprimento_unitario_e_e_ortogonal_as_arestas(self):
        a, b, c = np.array([1, 2, 3]), np.array([4, 2, 3]), np.array([1, 6, 3])
        n = tetraedro.normal_unitaria(a, b, c)
        self.assertAlmostEqual(np.linalg.norm(n), 1.0)
        self.assertAlmostEqual(float(n @ (b - a)), 0.0)
        self.assertAlmostEqual(float(n @ (c - a)), 0.0)

    def test_pontos_colineares_sao_rejeitados(self):
        self.assertIsNone(tetraedro.normal_unitaria([0, 0, 0], [1, 1, 1], [2, 2, 2]))

    def test_pontos_coincidentes_sao_rejeitados(self):
        self.assertIsNone(tetraedro.normal_unitaria([1, 2, 3], [1, 2, 3], [4, 5, 6]))
        self.assertIsNone(tetraedro.normal_unitaria([1, 2, 3], [1, 2, 3], [1, 2, 3]))


class TesteRotacoesEGeometria(unittest.TestCase):
    def test_matrizes_sao_ortogonais_e_tem_determinante_um(self):
        for eixo in range(3):
            matriz = tetraedro.rotacao(eixo, 0.73)
            np.testing.assert_allclose(matriz.T @ matriz, np.eye(3), atol=1e-12)
            self.assertAlmostEqual(np.linalg.det(matriz), 1.0)

    def test_eixo_invalido_gera_erro(self):
        with self.assertRaises(ValueError):
            tetraedro.rotacao(3, 0.0)

    def test_rotacao_completa_retorna_a_orientacao(self):
        for eixo in range(3):
            np.testing.assert_allclose(tetraedro.rotacao(eixo, 2 * math.pi), np.eye(3), atol=1e-12)
            final = (tetraedro.VERTICES - tetraedro.CENTRO) @ (
                tetraedro.rotacao(eixo, 2 * math.pi) @ tetraedro.POSE_INICIAL
            ).T
            np.testing.assert_allclose(final, tetraedro.pontos_no_quadro(0), atol=1e-12)

    def test_distancias_entre_vertices_sao_preservadas(self):
        originais = tetraedro.VERTICES
        distancias = np.linalg.norm(originais[:, None, :] - originais[None, :, :], axis=2)
        for quadro in [0, 149, 150, 299, 300, 449]:
            pontos = tetraedro.pontos_no_quadro(quadro)
            novas_distancias = np.linalg.norm(pontos[:, None, :] - pontos[None, :, :], axis=2)
            np.testing.assert_allclose(novas_distancias, distancias, atol=1e-12)

    def test_vertices_exigidos_e_centroide(self):
        esperados = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]])
        np.testing.assert_array_equal(tetraedro.VERTICES, esperados)
        np.testing.assert_allclose(tetraedro.CENTRO, [0.25, 0.25, 0.25])

    def test_quatro_cores_e_direcao_de_propagacao_da_luz(self):
        self.assertEqual(len(tetraedro.CORES), 4)
        self.assertEqual(len(set(tetraedro.CORES)), 4)
        np.testing.assert_array_equal(tetraedro.RAIO, [1, 0, 0])

    def test_normais_das_faces_apontam_para_fora(self):
        for face in tetraedro.FACES:
            a, b, c = tetraedro.VERTICES[list(face)]
            normal = tetraedro.normal_unitaria(a, b, c)
            centro_face = (a + b + c) / 3
            self.assertGreater(float(normal @ (centro_face - tetraedro.CENTRO)), 0)


class TesteAnimacao(unittest.TestCase):
    def test_450_quadros_cabem_na_area_de_projecao(self):
        margens = []
        for indice in range(tetraedro.TOTAL_QUADROS):
            projetados = np.array([tetraedro.projetar(p) for p in tetraedro.pontos_no_quadro(indice)])
            x_min, y_min = projetados.min(axis=0)
            x_max, y_max = projetados.max(axis=0)
            self.assertGreaterEqual(x_min, 0)
            self.assertLessEqual(x_max, tetraedro.W)
            self.assertGreaterEqual(y_min, 0)
            self.assertLessEqual(y_max, tetraedro.H)
            margens.append(min(x_min, y_min, tetraedro.W - x_max, tetraedro.H - y_max))
        # O contorno desenhado tem 4 pixels; existe margem suficiente além dele.
        self.assertGreater(min(margens), 8)

    def test_indice_de_quadro_fora_do_intervalo_gera_erro(self):
        with self.assertRaises(ValueError):
            tetraedro.pontos_no_quadro(450)


if __name__ == "__main__":
    unittest.main()
