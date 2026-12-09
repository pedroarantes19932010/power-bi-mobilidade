# Power BI | Mobilidade e rentabilidade

Projeto de portfólio de Pedro Arantes. O caso investiga **quanto sobra por hora online**, considerando receita, combustível e outros custos por turno na Uber e na 99. A base tem 90 turnos fictícios e foi reaproveitada do [Uber + 99 Analytics](https://github.com/pedroarantes19932010/uber-99-analytics).

**Habilidades demonstradas:** Power BI Desktop, Power Query (M), modelagem dimensional, DAX, visualização e validação de indicadores.

## Prévia dos indicadores

Base demonstrativa completa, sem filtros. Valores monetários em reais.

| Plataforma | Turnos | Horas online | Km | Receita | Custos | Resultado | R$/h |
|---|---:|---:|---:|---:|---:|---:|---:|
| Total | 90 | 470,75 | 9.714,00 | 20.093,00 | 2.525,64 | 17.567,36 | 37,32 |
| Uber | 45 | 233,50 | 4.655,00 | 9.944,75 | 1.210,30 | 8.734,45 | 37,41 |
| 99 | 45 | 237,25 | 5.059,00 | 10.148,25 | 1.315,34 | 8.832,91 | 37,23 |

### Resultado por hora e volume de turnos

Cada célula mostra R$/h e a quantidade de turnos entre parênteses. No relatório, use cor de fundo por resultado por hora.

| Dia | Tarde | Noite | Madrugada |
|---|---:|---:|---:|
| Segunda | 32,56 (4) | 36,23 (4) | 43,88 (4) |
| Terça | 26,32 (5) | 35,85 (4) | 45,74 (4) |
| Quarta | 30,60 (4) | 39,07 (5) | 45,32 (4) |
| Quinta | 31,10 (4) | 41,03 (4) | 37,78 (5) |
| Sexta | 31,01 (5) | 40,74 (4) | 38,59 (4) |
| Sábado | 35,28 (4) | 36,12 (5) | 40,82 (4) |
| Domingo | 36,23 (4) | 32,74 (4) | 42,22 (5) |

As diferenças da base fictícia servem para exercitar o modelo. O resultado por hora divide o resultado total pelas horas totais de cada recorte.

## Conferir a base antes de importar

Na pasta do repositório, execute `python scripts/verificar_base.py --conferir-readme` (Python 3.10 ou superior; não exige instalação de dependências). Ele valida o CSV, recalcula as duas tabelas acima e retorna erro se houver divergência. Para conferir outro arquivo, use `python scripts/verificar_base.py caminho/turnos.csv` sem essa opção. O script só lê o arquivo local e não envia dados.

Use as oito colunas de [turnos-demonstracao.csv](data/turnos-demonstracao.csv), separadas por ponto e vírgula, com datas `AAAA-MM-DD` e ponto decimal. O número exibido nos erros de validação corresponde ao registro de dados (1 é o primeiro depois do cabeçalho).

## Reproduzir no Power BI Desktop

1. Baixe o repositório. Em **Transformar dados → Gerenciar parâmetros**, crie o parâmetro de texto `CaminhoCsv` com o caminho absoluto de [turnos-demonstracao.csv](data/turnos-demonstracao.csv).
2. Crie uma consulta em branco chamada `Turnos`, cole [Turnos.pq](power-query/Turnos.pq) no Editor Avançado e aplique as alterações. O CSV usa ponto e vírgula e ponto decimal.
3. Em **Modelagem → Nova tabela**, cole [Calendario.dax](dax/Calendario.dax). Marque `Calendario` como tabela de datas usando `Date`. Relacione `Calendario[Date]` (1) a `Turnos[data]` (*), com filtro em direção a Turnos. Classifique `DiaSemana` por `DiaOrdem`.
4. Em **Modelagem → Novo parâmetro → Intervalo numérico**, crie `Gasolina` (decimal, 5 a 10, passo 0,05, padrão 6,65), `Consumo` (decimal, 30 a 50, passo 0,0625, padrão 38,4375) e `Meta` (inteiro, 0 a 100, passo 1, padrão 40). Mantenha essas tabelas sem relações com Turnos.
5. Crie as fórmulas de [Medidas.dax](dax/Medidas.dax) uma por vez com **Nova medida**. Se a configuração regional usar separadores DAX localizados, ajuste os separadores de argumento e decimal. Formate receita, resultado e custos em BRL.
6. Monte as duas páginas abaixo, compare os totais com esta prévia e salve o relatório como `mobilidade.pbix`.

| Página | Visuais |
|---|---|
| Rentabilidade | Cartões de receita, custos, horas e resultado por hora. Barras por aplicativo. Matriz com dia nas linhas, turno nas colunas e resultado por hora nos valores, com cor de fundo. Inclua quantidade de turnos na matriz para dar contexto. Filtros de aplicativo e ano-mês. |
| Simulador Factor 150 | Segmentações de gasolina, consumo e meta por hora, com seleção única. Cartões de custo simulado por km, resultado simulado por hora e receita por hora necessária para a meta. |

No simulador, combustível e manutenção estimados substituem os custos registrados. A reserva cobre relação, pneus e óleo. Para atualizar com dados reais, prepare um CSV local com as mesmas colunas, aponte o parâmetro para o novo arquivo e atualize o relatório. Quando os aplicativos rodarem juntos, contabilize horas e quilômetros uma única vez.

Se o filtro não selecionar nenhum turno, o cartão de receita por hora para a meta deve ficar em branco: não há horas ou quilometragem para estimar o custo nesse recorte.

Este repositório contém a base, as consultas, as medidas e a prévia calculada. O arquivo `.pbix` deve ser montado e validado no Power BI Desktop.
