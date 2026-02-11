# Otimização de Escalonamento Job Shop Flexível (FJSP) via Algoritmo Genético

Este projeto apresenta uma solução computacional para o problema de **Flexible Job Shop Scheduling Problem (FJSP)**. O objetivo é minimizar o *Makespan* (tempo total de produção) em um ambiente fabril com múltiplas máquinas e operações.

## 🎯 Objetivo do Projeto
Encontrar a sequência de produção e a distribuição de máquinas mais eficiente possível, respeitando as restrições de precedência das operações.

## ⚙️ Destaques Técnicos

O algoritmo foi desenvolvido utilizando uma abordagem de **Codificação Melhorada** para evitar soluções inválidas:

### 1. Representação do Indivíduo
* **Vetor OS (Operation Sequence):** Utiliza permutação com repetição para garantir a ordem tecnológica das tarefas.
* **Vetor MS (Machine Selection):** Define qual máquina executará cada tarefa baseada em índices relativos.

### 2. Operadores Genéticos Avançados
Para garantir a eficiência da evolução, foram implementados operadores específicos para este problema:

* **Cruzamento IPOX (Improved Precedence Operation Crossover):** * Aplicado no vetor de sequência.
    * Preserva a estrutura temporal dos Jobs de um pai e preenche os espaços com a ordem relativa do outro, garantindo que nenhuma precedência seja violada.
* **Cruzamento MPX (Multi-Point Crossover):**
    * Aplicado no vetor de máquinas.
    * Utiliza uma máscara binária para misturar as características de alocação de recursos dos pais, promovendo balanceamento de carga.

### 3. Mutação
* **Swap Mutation:** Troca a prioridade de execução entre dois Jobs distintos.
* **Machine Mutation:** Realoca uma operação para uma máquina diferente (dentro das opções compatíveis) para tentar reduzir gargalos.

## 🛠️ Como Executar
O projeto foi desenvolvido em **Python**. Para rodar:

1. Baixe os arquivos deste repositório.
2. Certifique-se de ter o Python instalado.
3. Execute o arquivo principal.

## 👥 Autores

Trabalho desenvolvido por:

* **Yan Lucas Santos Marra**
* **Gabriel Augusto Alves Borges**
* **Rodrigo Otávio Fernandes Rodrigues**
