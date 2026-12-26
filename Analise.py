import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sb
from pathlib import Path

PASTA_BASE = Path(__file__).resolve().parent
PASTA_GRAFICOS = PASTA_BASE / 'graficos'
PASTA_GRAFICOS.mkdir(exist_ok=True)

# Classe que carrega e analisa os dados
class Leitordados:
    def __init__(self, caminho):
        self.caminho = caminho
        self.dados = None
    # Carrega o CSV em self.dados   
    def carregar_dados(self):
        try:
            self.dados = pd.read_csv(self.caminho, delimiter=';')
            print("Dados carregados com sucesso!")
            print(self.dados.head())
            return True

        except Exception as e:
            print(f"Erro ao carregar os dados: {e}")
            return False
    # Métodos de análise
    def distribuicao_gols_mandante(self):
        if self.dados is None:
            print("Dados não carregados. Por favor, chame 'carregar_dados()' primeiro.")
            return

        # Verifica se a coluna existe
        if 'FullTimeHomeGoals' not in self.dados.columns:
            print("Coluna 'FullTimeHomeGoals' não encontrada nos dados.")
            print(f"Colunas disponíveis: {self.dados.columns.tolist()}")
            return

        plt.figure(figsize=(10, 6)) # Define o tamanho da figura
        sb.histplot(self.dados['FullTimeHomeGoals'], bins=range(0, int(self.dados['FullTimeHomeGoals'].max()) + 2), kde=True)
        plt.title('Distribuição de Gols Marcados em Casa')
        plt.xlabel('Gols')
        plt.ylabel('Frequência')
        plt.xticks(range(0, int(self.dados['FullTimeHomeGoals'].max()) + 2)) # Garante que todos os ticks dos gols apareçam
        plt.grid(axis='y', alpha=0.75) # Adiciona uma grade no eixo Y
        plt.savefig(PASTA_GRAFICOS / 'distribuicao_gols_mandante.png') # Salva o gráfico como uma imagem
        plt.show()
        plt.close() # Fecha a figura para liberar memória
        print("Gráfico 'distribuicao_gols_mandante.png' gerado com sucesso!")
    def numero_cartoes_vermelhos(self):
        if self.dados is None:
            print("Dados não carregados. Por favor, chame 'carregar_dados()' primeiro.")
            return
        if 'HomeRedCards' not in self.dados.columns or 'AwayRedCards' not in self.dados.columns:
            print("Uma ou ambas as colunas de cartões vermelhos não encontradas.")
            return
        self.dados['HomeRedCards'] = pd.to_numeric(self.dados['HomeRedCards'], errors='coerce')
        self.dados['AwayRedCards'] = pd.to_numeric(self.dados['AwayRedCards'], errors='coerce')
        self.dados.dropna(subset=['HomeRedCards', 'AwayRedCards'], inplace=True)
        total_home_red_cards = self.dados['HomeRedCards'].sum()
        total_away_red_cards = self.dados['AwayRedCards'].sum()
        data = {'Tipo de Time': ['Mandante', 'Visitante'],
                'Total de Cartões Vermelhos': [total_home_red_cards, total_away_red_cards]}
        df_red_cards = pd.DataFrame(data)
        plt.figure(figsize=(8, 6))
        sb.barplot(x='Tipo de Time', y='Total de Cartões Vermelhos', data=df_red_cards)
        plt.title('Número Total de Cartões Vermelhos por Tipo de Time')
        plt.xlabel('Tipo de Time')
        plt.ylabel('Total de Cartões Vermelhos')
        plt.savefig(PASTA_GRAFICOS / 'total_cartoes_vermelhos.png')
        plt.show()
        plt.close()
        print("Gráfico 'total_cartoes_vermelhos.png' gerado com sucesso!")         
    def total_escanteios_partida(self):
        if self.dados is None:
            print("Dados não carregados. Por favor, chame 'carregar_dados()' primeiro.")
            return
        if 'HomeCorners' not in self.dados.columns or 'AwayCorners' not in self.dados.columns:
            print("Uma ou ambas as colunas de escanteios não encontradas.")
            return
        self.dados['HomeCorners'] = pd.to_numeric(self.dados['HomeCorners'], errors='coerce')
        self.dados['AwayCorners'] = pd.to_numeric(self.dados['AwayCorners'], errors='coerce')
        self.dados.dropna(subset=['HomeCorners', 'AwayCorners'], inplace=True)
        self.dados['TotalCorners'] = self.dados['HomeCorners'] + self.dados['AwayCorners']
        plt.figure(figsize=(10, 6))
        sb.histplot(self.dados['TotalCorners'], bins=range(0, int(self.dados['TotalCorners'].max()) + 2), kde=True)
        plt.title('Distribuição do Total de Escanteios por Partida')
        plt.xlabel('Total de Escanteios')
        plt.ylabel('Frequência')
        plt.xticks(range(0, int(self.dados['TotalCorners'].max()) + 2, 2))
        plt.grid(axis='y', alpha=0.75)
        plt.savefig(PASTA_GRAFICOS / 'total_escanteios_partida.png')
        plt.show()
        plt.close()
        print("Gráfico 'total_escanteios_partida.png' gerado com sucesso!")
    def frequencia_resultados_finais(self):
        if self.dados is None:
            print("Dados não carregados. Por favor, chame 'carregar_dados()' primeiro.")
            return
        if 'FullTimeResult' not in self.dados.columns:
            print("Coluna 'FullTimeResult' não encontrada nos dados.")
            return
        result_counts = self.dados['FullTimeResult'].value_counts().reindex(['H', 'D', 'A'])
        df_results = result_counts.reset_index()
        df_results.columns = ['Resultado', 'Frequência']
        plt.figure(figsize=(8, 6))
        sb.barplot(x='Resultado', y='Frequência', data=df_results, order=['H', 'D', 'A'])
        plt.title('Frequência dos Resultados Finais (H=Casa, D=Empate, A=Fora)')
        plt.xlabel('Resultado')
        plt.ylabel('Frequência')
        plt.savefig(PASTA_GRAFICOS / 'frequencia_resultados_finais.png')
        plt.show()
        plt.close()
        print("Gráfico 'frequencia_resultados_finais.png' gerado com sucesso!")
    def distribuicao_chutes_gol_visitante(self):
        if self.dados is None:
            print("Dados não carregados. Por favor, chame 'carregar_dados()' primeiro.")
            return
        if 'AwayShotsOnTarget' not in self.dados.columns:
            print("Coluna 'AwayShotsOnTarget' não encontrada nos dados.")
            return
        self.dados['AwayShotsOnTarget'] = pd.to_numeric(self.dados['AwayShotsOnTarget'], errors='coerce')
        self.dados.dropna(subset=['AwayShotsOnTarget'], inplace=True)

        plt.figure(figsize=(10, 6))
        sb.histplot(self.dados['AwayShotsOnTarget'], bins=range(0, int(self.dados['AwayShotsOnTarget'].max()) + 2), kde=True)
        plt.title('Distribuição de Chutes ao Gol do Time Visitante')
        plt.xlabel('Chutes ao Gol')
        plt.ylabel('Frequência')
        plt.xticks(range(0, int(self.dados['AwayShotsOnTarget'].max()) + 2))
        plt.grid(axis='y', alpha=0.75)
        plt.savefig(PASTA_GRAFICOS / 'distribuicao_chutes_gol_visitante.png')
        plt.show()
        plt.close()
        print("Gráfico 'distribuicao_chutes_gol_visitante.png' gerado com sucesso!")
    def correlacao_chutes_gols_mandante(self):
        if self.dados is None:
            print("Dados não carregados. Por favor, chame 'carregar_dados()' primeiro.")
            return
        if 'HomeShots' not in self.dados.columns or 'FullTimeHomeGoals' not in self.dados.columns:
            print("Uma ou ambas as colunas 'HomeShots' ou 'FullTimeHomeGoals' não encontradas.")
            return
        self.dados['HomeShots'] = pd.to_numeric(self.dados['HomeShots'], errors='coerce')
        self.dados['FullTimeHomeGoals'] = pd.to_numeric(self.dados['FullTimeHomeGoals'], errors='coerce')
        df_clean = self.dados.dropna(subset=['HomeShots', 'FullTimeHomeGoals'])

        if df_clean.empty:
            print("Não há dados suficientes após a remoção de valores ausentes para calcular a correlação.")
            return

        correlation = df_clean['HomeShots'].corr(df_clean['FullTimeHomeGoals'])

        plt.figure(figsize=(10, 6))
        sb.regplot(x='HomeShots', y='FullTimeHomeGoals', data=df_clean, scatter_kws={'alpha':0.3})
        plt.title(f'Correlação entre Chutes e Gols do Time da Casa (Correlação: {correlation:.2f})')
        plt.xlabel('Chutes (Time da Casa)')
        plt.ylabel('Gols (Time da Casa)')
        plt.grid(True, linestyle='--', alpha=0.6)
        plt.savefig(PASTA_GRAFICOS / 'correlacao_chutes_gols_mandante.png')
        plt.show()
        plt.close()
        print(f"Gráfico 'correlacao_chutes_gols_mandante.png' gerado com sucesso! Correlação: {correlation:.2f}")
    def comparacao_cartoes_amarelos_vermelhos(self):
        if self.dados is None:
            print("Dados não carregados. Por favor, chame 'carregar_dados()' primeiro.")
            return
        cols = ['HomeYellowCards', 'AwayYellowCards', 'HomeRedCards', 'AwayRedCards']
        if not all(col in self.dados.columns for col in cols):
            print("Uma ou mais colunas de cartões não encontradas.")
            return
        
        # Converter colunas para numérico
        for col in cols:
            self.dados[col] = pd.to_numeric(self.dados[col], errors='coerce')
        self.dados.dropna(subset=cols, inplace=True)

        total_yellow_home = self.dados['HomeYellowCards'].sum()
        total_red_home = self.dados['HomeRedCards'].sum()
        total_yellow_away = self.dados['AwayYellowCards'].sum()
        total_red_away = self.dados['AwayRedCards'].sum()

        data = {
            'Tipo de Cartão': ['Amarelo', 'Vermelho', 'Amarelo', 'Vermelho'],
            'Tipo de Time': ['Mandante', 'Mandante', 'Visitante', 'Visitante'],
            'Total': [total_yellow_home, total_red_home, total_yellow_away, total_red_away]
        }
        df_cards = pd.DataFrame(data)

        plt.figure(figsize=(10, 7))
        sb.barplot(x='Tipo de Time', y='Total', hue='Tipo de Cartão', data=df_cards, palette={'Amarelo':'gold', 'Vermelho':'red'})
        plt.title('Comparação de Total de Cartões Amarelos e Vermelhos')
        plt.xlabel('Tipo de Time')
        plt.ylabel('Total de Cartões')
        plt.legend(title='Cartão')
        plt.savefig(PASTA_GRAFICOS / 'comparacao_cartoes_amarelos_vermelhos.png')
        plt.show()
        plt.close()
        print("Gráfico 'comparacao_cartoes_amarelos_vermelhos.png' gerado com sucesso!")
    def tabela_correlacao_quantitativas(self):
        if self.dados is None:
            print("Dados não carregados. Por favor, chame 'carregar_dados()' primeiro.")
            return
        
        
        numeric_df = self.dados.select_dtypes(include=['number'])

        if numeric_df.empty:
            print("Não há colunas quantitativas para calcular a correlação.")
            return

      
        correlation_matrix = numeric_df.corr()
        
        print("\nTabela de Correlação de Variáveis Quantitativas:")
        print(correlation_matrix.round(2).to_string())

    def heatmap_correlacao(self):
        if self.dados is None:
            print("Dados não carregados. Por favor, chame 'carregar_dados()' primeiro.")
            return
        
        numeric_df = self.dados.select_dtypes(include=['number'])

        if numeric_df.empty:
            print("Não há colunas quantitativas para gerar o heatmap de correlação.")
            return

        correlation_matrix = numeric_df.corr()

        plt.figure(figsize=(16, 12)) 
        sb.heatmap(correlation_matrix, annot=True, cmap='coolwarm', fmt=".2f", linewidths=.5)
        plt.title('Heatmap da Matriz de Correlação entre Variáveis Quantitativas')
        plt.xticks(rotation=45, ha='right') 
        plt.yticks(rotation=0)
        plt.tight_layout() 
        plt.savefig(PASTA_GRAFICOS / 'heatmap_correlacao.png')
        plt.show()
        plt.close()
        print("Gráfico 'heatmap_correlacao.png' gerado com sucesso!")

# Caminho do arquivo de dados
caminho_arquivo = PASTA_BASE / "epl_final.csv"

leitor = Leitordados(caminho_arquivo)


if leitor.carregar_dados():

    leitor.comparacao_cartoes_amarelos_vermelhos()
    leitor.correlacao_chutes_gols_mandante()
    leitor.distribuicao_chutes_gol_visitante()
    leitor.numero_cartoes_vermelhos()
    leitor.distribuicao_gols_mandante()
    leitor.total_escanteios_partida()
    leitor.frequencia_resultados_finais()
    leitor.tabela_correlacao_quantitativas()
    leitor.heatmap_correlacao()

else:
    print("Não foi possível executar as análises.")