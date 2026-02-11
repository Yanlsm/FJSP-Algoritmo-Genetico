import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import random


def copiar_ind(ind):

    return {
        'os': ind['os'][:],  # O [:] cria uma cópia da lista
        'ms': ind['ms'][:],
        'fitness': ind['fitness']
    }


POP_SIZE = 600
MAX_GEN = 400
PROB_CRUZAMENTO = 0.9
PROB_MUTACAO = 0.05


def ler_arquivo(nome_arquivo):
    """
    Retorna 'jobs' como uma lista de listas de listas:
    jobs[job_id][op_id] = [(maq_id, tempo), (maq_id, tempo)...]
    """
    jobs = []
    num_maquinas_total = 0

    try:
        with open(nome_arquivo, 'r') as f:
            linhas = [l.strip() for l in f if l.strip()]

            # Pula cabeçalho se existir
            inicio = 0
            if len(linhas[0].split()) <= 3:
                inicio = 1

            for linha in linhas[inicio:]:

                partes = list(map(int, linha.split()))
                num_ops = partes[0]
                idx = 1
                ops_do_job = []

                for _ in range(num_ops):
                    # número de opções de máquinas para a operação atual
                    qtd_opcoes = partes[idx]
                    idx += 1
                    opcoes_maq = []
                    for _ in range(qtd_opcoes):
                        m_id = partes[idx]
                        tempo = partes[idx+1]
                        idx += 2
                        opcoes_maq.append((m_id, tempo))
                        if m_id + 1 > num_maquinas_total:
                            num_maquinas_total = m_id + 1
                    ops_do_job.append(opcoes_maq)
                jobs.append(ops_do_job)
        return jobs, num_maquinas_total
    except FileNotFoundError:
        return None, 0


"""'''
jobs = [
    # --- JOB 0 (Índice 0) ---
    [
        [(5, 10), (1, 12)],       # Op 0: Tem 2 opções
        [(2, 6), (3, 8), (4, 9)],  # Op 1: Tem 3 opções (tamanho diferente!)
        [(0, 5)]                  # Op 2: Tem 1 opção
    ],

    # --- JOB 1 (Índice 1) ---
    [
        [(1, 15), (2, 10)],       # Op 0
        [(3, 5)]                  # Op 1
    ]
]

"""


"""
individuo = {
    'os': [0, 1, 0, 2, 1, 2],  # A ordem de execução (Sequência)
    'ms': [0, 1, 0, 2, 1, 0],  # As escolhas de máquinas (Seleção)
    'fitness': 45              # A nota final (Tempo total / Makespan)
}
"""


def calcular_makespan(individuo, jobs, total_maquinas):
    # Relógios
    tempo_maq = [0] * total_maquinas
    tempo_job = [0] * len(jobs)
    contador_ops = [0] * len(jobs)

    # Mapeamento do vetor MS
    mapa_ms = []
    c = 0
    for job in jobs:
        mapa_ms.append(c)
        c += len(job)

    for job_id in individuo['os']:
        op_idx = contador_ops[job_id]

        # Acessa dados brutos da lista jobs
        opcoes_disponiveis = jobs[job_id][op_idx]

        # Acha qual máquina foi escolhida no vetor MS
        idx_global = mapa_ms[job_id] + op_idx
        escolha = individuo['ms'][idx_global]

        maq_real, tempo = opcoes_disponiveis[escolha]

        inicio = max(tempo_maq[maq_real], tempo_job[job_id])
        fim = inicio + tempo

        tempo_maq[maq_real] = fim
        tempo_job[job_id] = fim
        contador_ops[job_id] += 1

    individuo['fitness'] = max(tempo_maq)


def criar_populacao(jobs, total_maquinas):
    populacao = []
    base_os = []
    for j_id, job in enumerate(jobs):
        base_os.extend([j_id] * len(job))

    for _ in range(POP_SIZE):
        # O Individuo agora é só um dicionário
        ind = {'os': base_os[:], 'ms': [], 'fitness': float('inf')}
        random.shuffle(ind['os'])

        # Inicialização Random Greedy
        for job in jobs:
            for opcoes in job:  # 'opcoes' é a lista de tuplas (maq, tempo)
                if len(opcoes) < 2:
                    ind['ms'].append(0)
                else:
                    idx1, idx2 = random.sample(range(len(opcoes)), 2)
                    # Lógica Greedy (80% chance de pegar o mais rápido)
                    if random.random() < 0.8:
                        if opcoes[idx1][1] < opcoes[idx2][1]:
                            ind['ms'].append(idx1)
                        else:
                            ind['ms'].append(idx2)
                    else:
                        ind['ms'].append(idx1)

        calcular_makespan(ind, jobs, total_maquinas)
        populacao.append(ind)
    return populacao


def cruzar(p1, p2, num_jobs):
    # Cria filhos como dicionários vazios
    f1 = {'os': [-1]*len(p1['os']), 'ms': [], 'fitness': 0}
    f2 = {'os': [-1]*len(p2['os']), 'ms': [], 'fitness': 0}

    # IPOX (Sequência)
    jobs_set_a = set(random.sample(range(num_jobs), num_jobs // 2))

    # Copia Set A
    for i in range(len(p1['os'])):
        if p1['os'][i] in jobs_set_a:
            f1['os'][i] = p1['os'][i]
        if p2['os'][i] in jobs_set_a:
            f2['os'][i] = p2['os'][i]

    # Preenche buracos
    idx_p2 = 0
    for i in range(len(f1['os'])):
        if f1['os'][i] == -1:
            while p2['os'][idx_p2] in jobs_set_a:
                idx_p2 += 1
            f1['os'][i] = p2['os'][idx_p2]
            idx_p2 += 1

    idx_p1 = 0
    for i in range(len(f2['os'])):
        if f2['os'][i] == -1:
            while p1['os'][idx_p1] in jobs_set_a:
                idx_p1 += 1
            f2['os'][i] = p1['os'][idx_p1]
            idx_p1 += 1

    # MPX (Máquinas) - 50/50
    for i in range(len(p1['ms'])):
        if random.random() < 0.5:
            f1['ms'].append(p1['ms'][i])
            f2['ms'].append(p2['ms'][i])
        else:
            f1['ms'].append(p2['ms'][i])
            f2['ms'].append(p1['ms'][i])

    return f1, f2


def mutar(ind, jobs):
    # Swap OS
    if random.random() < PROB_MUTACAO:
        i1, i2 = random.sample(range(len(ind['os'])), 2)
        ind['os'][i1], ind['os'][i2] = ind['os'][i2], ind['os'][i1]

    # Muda Máquina MS
    if random.random() < PROB_MUTACAO:
        idx = random.randint(0, len(ind['ms']) - 1)
        # Acha qual operação é essa
        cont = 0
        for job in jobs:
            for opcoes in job:
                if cont == idx:
                    if len(opcoes) > 1:
                        ind['ms'][idx] = random.randint(0, len(opcoes) - 1)
                    return
                cont += 1


if __name__ == "__main__":
    import time

    ARQUIVO_ALVO = "mk13.txt"
    META_DESEJADA = 353
    MAX_TENTATIVAS = 50

    print(f"\n{'#'*60}")
    print(f" INICIANDO PROTOCOLO DE FORÇA BRUTA")
    print(f" Arquivo: {ARQUIVO_ALVO}")
    print(f" Alvo: {META_DESEJADA}")
    print(f" Tentativas Máx: {MAX_TENTATIVAS}")
    print(f"{'#'*60}\n")

    jobs, num_maqs = ler_arquivo(ARQUIVO_ALVO)

    if not jobs:
        print("Erro ao ler arquivo.")
        exit()

    melhor_absoluto_valor = 999999
    melhor_absoluto_cromossomo = None

    inicio_total = time.time()

    for tentativa in range(1, MAX_TENTATIVAS + 1):
        start_time = time.time()

        # 1. Cria População Inicial
        pop = criar_populacao(jobs, num_maqs)
        melhor_local = min(pop, key=lambda x: x['fitness'])

        # 2. Loop Evolutivo
        for g in range(MAX_GEN):
            nova_pop = [copiar_ind(melhor_local)]  # Elitismo (mantém o melhor)

            while len(nova_pop) < POP_SIZE:
                # Torneio
                p1 = min(random.sample(pop, 5), key=lambda x: x['fitness'])
                p2 = min(random.sample(pop, 5), key=lambda x: x['fitness'])

                # Cruzamento
                if random.random() < PROB_CRUZAMENTO:
                    f1, f2 = cruzar(p1, p2, len(jobs))
                else:
                    f1, f2 = copiar_ind(p1), copiar_ind(p2)

                # Mutação (Aqui usamos a sua função padrão)
                # DICA: Se estiver travado, aumente a PROB_MUTACAO lá em cima
                mutar(f1, jobs)
                mutar(f2, jobs)

                calcular_makespan(f1, jobs, num_maqs)
                calcular_makespan(f2, jobs, num_maqs)

                nova_pop.extend([f1, f2])

            # Atualiza população
            pop = sorted(nova_pop, key=lambda x: x['fitness'])[:POP_SIZE]
            melhor_da_geracao = pop[0]

            # Atualiza o melhor local desta rodada
            if melhor_da_geracao['fitness'] < melhor_local['fitness']:
                melhor_local = melhor_da_geracao

        # 3. Fim da Rodada
        tempo_rodada = time.time() - start_time
        print(
            f"[Rodada {tentativa:02d}] Resultado: {melhor_local['fitness']} | Tempo: {tempo_rodada:.1f}s")

        # 4. Verifica se bateu o recorde global desta sessão
        if melhor_local['fitness'] < melhor_absoluto_valor:
            melhor_absoluto_valor = melhor_local['fitness']
            melhor_absoluto_cromossomo = copiar_ind(melhor_local)
            print(
                f"  >>> NOVO RECORDE ENCONTRADO: {melhor_absoluto_valor} <<<")

        # 5. CONDIÇÃO DE PARADA (SUCESSO)
        if melhor_absoluto_valor <= META_DESEJADA:
            print(f"\n{'='*60}")
            print(f"S U C E S S O ! ! !")
            print(f"Meta de {META_DESEJADA} atingida na rodada {tentativa}!")
            print(f"Makespan Final: {melhor_absoluto_valor}")
            print(f"{'='*60}")
            break  # Sai do loop for e encerra

    tempo_total = time.time() - inicio_total
    print(f"\nFim da Execução.")
    print(f"Melhor Resultado Geral: {melhor_absoluto_valor}")
    print(f"Tempo Total: {tempo_total:.1f}s")


def desenhar_gantt(individuo, jobs, num_maquinas, titulo="Gráfico de Gantt - Solução FJSP"):
    """
    Decodifica o indivíduo e plota o Gráfico de Gantt.
    """

    tempo_maq = [0] * num_maquinas
    tempo_job = [0] * len(jobs)
    contador_ops = [0] * len(jobs)

    agendamento = []

    # Mapeamento do vetor MS
    mapa_ms = []
    c = 0
    for job in jobs:
        mapa_ms.append(c)
        c += len(job)

    for job_id in individuo['os']:
        op_idx = contador_ops[job_id]
        opcoes = jobs[job_id][op_idx]

        # Identifica a máquina
        idx_global = mapa_ms[job_id] + op_idx
        escolha = individuo['ms'][idx_global]
        maq_real, duracao = opcoes[escolha]

        # Calcula tempos
        inicio = max(tempo_maq[maq_real], tempo_job[job_id])
        fim = inicio + duracao

        # Atualiza vetores auxiliares
        tempo_maq[maq_real] = fim
        tempo_job[job_id] = fim
        contador_ops[job_id] += 1

        # Guarda para plotar
        agendamento.append((maq_real, inicio, duracao, job_id, op_idx))

    # plotagem
    fig, ax = plt.subplots(figsize=(12, 6))

    cores = plt.cm.tab20.colors  # Paleta de 20 cores

    # Desenha as barras
    for (m_id, inicio, duracao, j_id, op_id) in agendamento:
        cor = cores[j_id % len(cores)]

        ax.barh(y=m_id, width=duracao, left=inicio, height=0.6,
                color=cor, edgecolor='black', alpha=0.8)

        texto = f"J{j_id+1}"
        ax.text(inicio + duracao/2, m_id, texto, ha='center',
                va='center', color='white', fontsize=8, fontweight='bold')

    # --- 3. Formatação do Gráfico ---
    ax.set_xlabel('Tempo (Unidades)')
    ax.set_ylabel('Máquinas')
    ax.set_title(f"{titulo} (Makespan: {individuo['fitness']})")

    ax.set_yticks(range(num_maquinas))
    ax.set_yticklabels([f"M{i+1}" for i in range(num_maquinas)])

    ax.grid(axis='x', linestyle='--', alpha=0.5)
    ax.set_ylim(-0.5, num_maquinas - 0.5)
    ax.invert_yaxis()  # M1 no topo

    plt.tight_layout()
    plt.show()


if melhor_absoluto_cromossomo:
    desenhar_gantt(melhor_absoluto_cromossomo, jobs,
                   num_maqs, titulo="Solução MK13 30x10")


def validar_solucao(individuo, jobs, num_maquinas):
    # 1. Reconstrói o agendamento
    tempo_maq = [0] * num_maquinas
    tempo_job = [0] * len(jobs)
    contador_ops = [0] * len(jobs)

    mapa_ms = []
    c = 0
    for job in jobs:
        mapa_ms.append(c)
        c += len(job)

    print("--- INICIANDO VALIDAÇÃO ---")

    for i, job_id in enumerate(individuo['os']):
        op_idx = contador_ops[job_id]

        # Pega a máquina escolhida
        opcoes = jobs[job_id][op_idx]
        idx_global = mapa_ms[job_id] + op_idx
        escolha = individuo['ms'][idx_global]
        maq_id, duracao = opcoes[escolha]

        disponibilidade_maq = tempo_maq[maq_id]
        disponibilidade_job = tempo_job[job_id]

        inicio_real = max(disponibilidade_maq, disponibilidade_job)
        fim_real = inicio_real + duracao

        # Atualiza
        tempo_maq[maq_id] = fim_real
        tempo_job[job_id] = fim_real
        contador_ops[job_id] += 1

    makespan_calculado = max(tempo_maq)

    print(f"Makespan Recalculado: {makespan_calculado}")
    print(f"Makespan no Indivíduo: {individuo['fitness']}")

    if makespan_calculado == individuo['fitness']:
        print(" VALIDAÇÃO: SUCESSO! O cálculo está matematicamente perfeito.")
    else:
        print(" VALIDAÇÃO: ERRO! O valor do fitness não bate com a simulação real.")


validar_solucao(melhor_absoluto_cromossomo, jobs, num_maqs)
