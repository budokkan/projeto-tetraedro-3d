# Fundamentação matemática

## Produto vetorial e fail-safe

Dados três pontos $A,B,C \in \mathbb{R}^3$, formamos as arestas $u=B-A$ e $v=C-A$. O produto vetorial

$$n=u\times v$$

é perpendicular ao plano do triângulo. A normal unitária é \(\hat n=n/\|n\|\). Quando \(\|n\|\) é nulo em relação à escala das arestas, os pontos são colineares ou coincidentes; nesse caso a função retorna `None`, evitando divisão por zero.

## Orientação das faces

O centro geométrico é a média dos quatro vértices, \(G=(A+B+C+D)/4=(1/4,1/4,1/4)\). A ordem dos índices de cada face é escolhida para que a normal tenha produto escalar positivo com o vetor que vai do centro à face. Isso orienta as normais para fora e permite o descarte de faces traseiras.

## Rotações e centroide

Uma matriz de rotação preserva comprimentos e ângulos: \(R^TR=I\) e \(\det(R)=1\). Para girar ao redor do centroide, a transformação de um vértice \(p\) é \(p'=R(p-G)+G\). A implementação centraliza os vértices antes de transformar e a projeção os coloca em torno do centro da tela.

Os intervalos são de 150 quadros cada. No instante representado por cada quadro, o ângulo é \(2\pi\Delta t/5\), com eixo X no primeiro intervalo, Y no segundo e Z no terceiro.

## Iluminação

A direção dada no enunciado descreve a propagação do raio. A direção até a fonte é o vetor oposto \(L=(-1,0,0)\). Lambert calcula \(d=\max(0,\hat n\cdot L)\), que pondera a luz difusa. O modelo também soma um termo ambiente e o brilho especular de Phong, calculado pela reflexão de \(L\) e pelo vetor da câmera \(V=(0,0,1)\).

## Projeção e símbolos

A projeção ortográfica não escala o objeto com a profundidade: \((x,y,z)\mapsto(400+365x,320-365y)\). Os ornamentos são definidos em coordenadas locais do triângulo e mapeados por combinação baricêntrica dos três vértices. Assim, permanecem na face durante as rotações e recebem a mesma iluminação da superfície.
