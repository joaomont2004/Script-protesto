"""
Gerador de Queries UPDATE para mudança de status para PROTESTO
--------------------------------------------------------------
Como usar:
  1. Coloque este script na mesma pasta que os arquivos
  2. Execute: python gerar_queries_protesto.py
  3. O arquivo queries_protesto.sql será gerado com todos os UPDATEs

Arquivos necessários:
  - Excel com os pacientes a alterar (coluna "Cod" = código fantasia)
  - CSV exportado do banco com NR_SEQ_UNIDADE_PCOC, NR_SEQ_PACIENTE_PCOC, NR_SEQ_FANTASIA_PCOC
"""

import pandas as pd
import sys
import os
from datetime import datetime

# ─── CONFIGURAÇÕES ────────────────────────────────────────────────────────────
# Altere os nomes dos arquivos aqui se necessário
ARQUIVO_EXCEL = "pacientes_para_protestar.xlsx"   # tabela recebida com os pacientes
ARQUIVO_CSV   = "pacientes_banco.csv"              # exportação do banco
ARQUIVO_SQL   = "queries_protesto.sql"             # arquivo de saída
# ──────────────────────────────────────────────────────────────────────────────

def carregar_excel(caminho):
    """Carrega o Excel e extrai os códigos fantasia da coluna 'Cod'."""
    print(f"[INFO] Carregando Excel: {caminho}")
    try:
        df = pd.read_excel(caminho, dtype=str, header=1)  # header na linha 2 (após título "Orthodontic - Sistema")
    except FileNotFoundError:
        print(f"[ERRO] Arquivo não encontrado: {caminho}")
        sys.exit(1)

    # Procura coluna Cod (case-insensitive)
    col_cod = next((c for c in df.columns if c.strip().lower() == "cod"), None)
    if col_cod is None:
        print(f"[ERRO] Coluna 'Cod' não encontrada no Excel. Colunas disponíveis: {list(df.columns)}")
        sys.exit(1)

    codigos = df[col_cod].dropna().str.strip().unique().tolist()
    print(f"   [OK] {len(codigos)} códigos fantasia encontrados")
    return codigos

def carregar_csv(caminho):
    """Carrega o CSV exportado do banco."""
    print(f"[INFO] Carregando CSV do banco: {caminho}")
    try:
        df = pd.read_csv(caminho, dtype=str)
    except FileNotFoundError:
        print(f"[ERRO] Arquivo não encontrado: {caminho}")
        sys.exit(1)

    # Normaliza nomes de colunas (remove espaços, aspas)
    df.columns = [c.strip().strip('"') for c in df.columns]

    colunas_esperadas = ["NR_SEQ_UNIDADE_PCOC", "NR_SEQ_PACIENTE_PCOC", "NR_SEQ_FANTASIA_PCOC"]
    faltando = [c for c in colunas_esperadas if c not in df.columns]
    if faltando:
        print(f"[ERRO] Colunas não encontradas no CSV: {faltando}")
        print(f"   Colunas disponíveis: {list(df.columns)}")
        sys.exit(1)

    # Limpa espaços
    for col in colunas_esperadas:
        df[col] = df[col].str.strip()

    print(f"   [OK] {len(df)} registros carregados do banco")
    return df

def gerar_queries(codigos_excel, df_banco):
    """Faz o cruzamento e gera as queries UPDATE."""
    
    # Filtra apenas os registros que estão na lista do Excel
    df_match = df_banco[df_banco["NR_SEQ_FANTASIA_PCOC"].isin(codigos_excel)].copy()

    # Identifica códigos sem correspondência
    encontrados = set(df_match["NR_SEQ_FANTASIA_PCOC"].unique())
    nao_encontrados = [c for c in codigos_excel if c not in encontrados]

    print(f"\n[RESUMO] Resultado do cruzamento:")
    print(f"   [OK] {len(df_match)} registros encontrados no banco")
    if nao_encontrados:
        print(f"   [AVISO]  {len(nao_encontrados)} códigos fantasia NÃO encontrados no banco:")
        for c in nao_encontrados:
            print(f"      - {c}")

    # Gera as queries
    queries = []
    queries.append(f"-- Queries geradas em {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    queries.append(f"-- Total de UPDATEs: {len(df_match)}")
    queries.append(f"-- Fonte: {ARQUIVO_EXCEL} + {ARQUIVO_CSV}")
    queries.append("")

    for _, row in df_match.iterrows():
        seq     = row["NR_SEQ_PACIENTE_PCOC"]
        unidade = row["NR_SEQ_UNIDADE_PCOC"]
        fantasia = row["NR_SEQ_FANTASIA_PCOC"]

        query = (
            f"UPDATE pacientes "
            f"SET DS_SITUACAO_PCOC = 'PROTESTO', DT_ALT_SITUACAO_PCOC = NOW() "
            f"WHERE NR_SEQ_PACIENTE_PCOC = {seq} "
            f"AND DS_SITUACAO_PCOC = 'A PROTESTAR' "
            f"AND NR_SEQ_UNIDADE_PCOC = {unidade}; "
            f"-- fantasia: {fantasia}"
        )
        queries.append(query)

    return queries

def salvar_sql(queries, caminho):
    """Salva as queries em arquivo .sql."""
    with open(caminho, "w", encoding="utf-8") as f:
        f.write("\n".join(queries))
    print(f"\n[SUCESSO] Arquivo gerado: {caminho} ({len(queries)-4} queries)")

def main():
    print("=" * 55)
    print("  Gerador de Queries UPDATE -> PROTESTO")
    print("=" * 55)

    # Verifica se os arquivos existem, senão mostra instrução
    if not os.path.exists(ARQUIVO_EXCEL):
        print(f"\n[AVISO]  Arquivo Excel não encontrado: '{ARQUIVO_EXCEL}'")
        print("   Renomeie seu arquivo Excel para esse nome, ou edite")
        print("   a variável ARQUIVO_EXCEL no topo do script.")
        sys.exit(1)

    if not os.path.exists(ARQUIVO_CSV):
        print(f"\n[AVISO]  Arquivo CSV não encontrado: '{ARQUIVO_CSV}'")
        print("   Renomeie o CSV exportado do banco para esse nome, ou edite")
        print("   a variável ARQUIVO_CSV no topo do script.")
        sys.exit(1)

    codigos_excel = carregar_excel(ARQUIVO_EXCEL)
    df_banco      = carregar_csv(ARQUIVO_CSV)
    queries       = gerar_queries(codigos_excel, df_banco)
    salvar_sql(queries, ARQUIVO_SQL)

    print("\nPróximo passo: abra o arquivo .sql e execute no MariaDB.")
    print("=" * 55)

if __name__ == "__main__":
    main()
