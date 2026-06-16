GERADOR DE QUERIES UPDATE PARA PROTESTO

Este script realiza o cruzamento entre uma planilha de pacientes e uma exportação do banco de dados, gerando automaticamente queries SQL para alterar pacientes com status A PROTESTAR para PROTESTO.

==================================================
REQUISITOS
==================================================

- Python 3.10 ou superior
- pandas
- openpyxl

Instalação:

pip install pandas openpyxl

==================================================
ARQUIVOS NECESSÁRIOS
==================================================

1. Planilha Excel

Nome esperado:
pacientes_para_protestar.xlsx

A planilha deve conter uma coluna chamada:
Cod

2. Exportação CSV do Banco

Nome esperado:
pacientes_banco.csv

O arquivo deve conter as colunas:

NR_SEQ_UNIDADE_PCOC
NR_SEQ_PACIENTE_PCOC
NR_SEQ_FANTASIA_PCOC

==================================================
ESTRUTURA DA PASTA
==================================================

teste_script/
|-- gerar_queries_protesto.py
|-- pacientes_para_protestar.xlsx
`-- pacientes_banco.csv

==================================================
COMO EXECUTAR
==================================================

python gerar_queries_protesto.py

ou

py gerar_queries_protesto.py

==================================================
RESULTADO
==================================================

Será gerado o arquivo:

queries_protesto.sql

==================================================
POSSÍVEIS PROBLEMAS
==================================================

1. Arquivo Excel não encontrado

Verifique se o nome é exatamente:
pacientes_para_protestar.xlsx

2. Arquivo CSV não encontrado

Verifique se o nome é exatamente:
pacientes_banco.csv

3. Coluna Cod não encontrada

Confirme que existe uma coluna chamada Cod na planilha.

4. Dependências ausentes

pip install pandas openpyxl

==================================================
OBSERVAÇÕES
==================================================

- O script apenas gera as queries SQL.
- Nenhuma alteração é feita diretamente no banco.
- Revise o arquivo SQL antes da execução.
- Apenas pacientes com situação A PROTESTAR serão atualizados.

==================================================
EXEMPLO DE FLUXO
==================================================

1. Exportar os pacientes do banco para pacientes_banco.csv
2. Salvar a planilha recebida como pacientes_para_protestar.xlsx
3. Colocar ambos na mesma pasta do script
4. Executar o script
5. Validar o arquivo queries_protesto.sql
6. Executar as queries no banco de dados
