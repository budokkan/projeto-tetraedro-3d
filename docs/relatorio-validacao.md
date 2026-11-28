# Relatório de validação

Validação executada em 28/11/2026 no ambiente Linux disponível.

## Ambiente

- Python 3.14.4
- NumPy 2.3.5
- Pillow 12.1.1
- FFmpeg/FFprobe 8.0.1

## Testes automatizados

Comando executado: `python3 -m unittest discover -s tests -v`.

Resultado: **13 testes passaram**. Foram cobertos cálculo e comprimento da normal, ortogonalidade, pontos colineares e coincidentes, matrizes de rotação, determinante, retorno da geometria após volta completa, distâncias, vértices e centroide exigidos, orientação externa das faces, direção da luz e enquadramento em todos os 450 quadros.

## Especificações do vídeo

O arquivo `output/tetraedro_zelda.mp4` foi regenerado pelo código em `src/tetraedro_zelda.py` e inspecionado com FFprobe:

| Propriedade | Resultado | Requisito |
| --- | --- | --- |
| Contêiner | MP4 (`mov,mp4,m4a,3gp,3g2,mj2`) | MP4 |
| Codec de vídeo | H.264 | — |
| Resolução | 800 × 640 | 800 × 640 |
| Taxa de quadros | 30/1 FPS | 30 FPS |
| Duração | 15.000 s | 15 s |
| Quadros | 450 | 450 |
| Tamanho | 1.290.651 bytes (aprox. 1,23 MiB) | abaixo de 100 MB |

FFprobe informou: `codec_name=h264`, `width=800`, `height=640`, `r_frame_rate=30/1`, `nb_frames=450`, `duration=15.000000`.

## Enquadramento

Os 450 quadros foram verificados numericamente. A menor distância entre qualquer vértice projetado e uma borda da imagem foi **26,76 pixels**; isso deixa margem além do contorno de 4 pixels. Nenhum vértice sai da área de 800 × 640.

## Inspeção visual

Quadros extraídos do MP4 em **1 s, 5 s, 9 s, 10 s e 14,9 s** foram inspecionados. Os símbolos acompanham as superfícies, o objeto permanece dentro da tela e há variação perceptível de faces iluminadas e cores conforme a rotação. `assets/preview.png` contém um quadro da animação.

## Pendências

- O diretório `.git` estava inicialmente vazio, sem histórico local. O repositório foi inicializado e o histórico remoto de `main` foi buscado antes da criação da branch, preservando o commit original.
- A integração GitHub do ambiente respondeu `403 Resource not accessible by integration`. A publicação foi concluída pelo Git no terminal local, sem alterar `main`.
- A autenticação do GitHub CLI e o acesso ao keyring do ambiente Codex também apresentaram falhas. O GitHub CLI foi autenticado e configurado no terminal local, onde o push normal foi concluído.
- Os quatro commits foram publicados com sucesso em `feature/estrutura-documentacao-validacao`: `cefc09d`, `1a5bdc3`, `12e11b2` e `2ad9e8c`.
- O [Pull Request #1](https://github.com/budokkan/projeto-tetraedro-3d/pull/1) foi revisado e integrado à `main` no merge commit `53b34adb51d9066a490d8fe58edd761055f2a6a6`.
- A [Release v1.0.0 — Tetraedro 3D — Zelda Edition](https://github.com/budokkan/projeto-tetraedro-3d/releases/tag/v1.0.0) foi publicada como versão estável e `latest`, sem ser rascunho ou pré-lançamento. Os anexos `tetraedro_zelda.py` e `tetraedro_zelda.mp4` foram confirmados no GitHub.
- Pendências de publicação: nenhuma. A revisão e integração do PR #1 e a publicação da Release foram concluídas.
