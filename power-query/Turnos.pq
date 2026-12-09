let
    Fonte = Csv.Document(File.Contents(CaminhoCsv),
        [Delimiter=";", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalhos = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),
    Obrigatorias = {"data", "aplicativo", "turno", "horas_online", "km_total", "receita", "combustivel", "outros_custos"},
    Faltantes = List.Difference(Obrigatorias, Table.ColumnNames(Cabecalhos)),
    Colunas = if List.IsEmpty(Faltantes) then Table.SelectColumns(Cabecalhos, Obrigatorias)
        else error ("Colunas obrigatórias ausentes: " & Text.Combine(Faltantes, ", ")),
    Registros = Table.AddIndexColumn(Colunas, "_registro", 1, 1, Int64.Type),
    Tipos = Table.TransformColumnTypes(Registros,
        {{"data", type date}, {"aplicativo", type text}, {"turno", type text},
         {"horas_online", type number}, {"km_total", type number}, {"receita", Currency.Type},
         {"combustivel", Currency.Type}, {"outros_custos", Currency.Type}}, "en-US"),
    Textos = Table.TransformColumns(Tipos, {{"aplicativo", Text.Trim, type text}, {"turno", Text.Trim, type text}}),
    ErrosDeTipo = Table.SelectRowsWithErrors(Textos, Obrigatorias),
    Verificados = if Table.IsEmpty(ErrosDeTipo) then Textos
        else error ("Formato inválido no registro " & Text.From(ErrosDeTipo{0}[_registro]) &
            ". Use data AAAA-MM-DD e números com ponto decimal."),
    Invalidos = Table.SelectRows(Verificados, each [data] = null or [horas_online] = null or [horas_online] <= 0
        or [km_total] = null or [km_total] < 0 or [receita] = null or [combustivel] = null or [outros_custos] = null
        or not List.Contains({"Uber", "99"}, [aplicativo])
        or not List.Contains({"Tarde", "Noite", "Madrugada"}, [turno])),
    Validados = if Table.IsEmpty(Verificados) then error "O CSV precisa de pelo menos um turno."
        else if Table.IsEmpty(Invalidos) then Table.RemoveColumns(Verificados, {"_registro"})
        else error ("Dados inválidos no registro " & Text.From(Invalidos{0}[_registro]) &
            ". Confira campos vazios, horas, distância, aplicativo e turno.")
in
    Validados
