let
    Fonte = Csv.Document(File.Contents(CaminhoCsv),
        [Delimiter=";", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalhos = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),
    Colunas = Table.SelectColumns(Cabecalhos,
        {"data", "aplicativo", "turno", "horas_online", "km_total", "receita", "combustivel", "outros_custos"}),
    Tipos = Table.TransformColumnTypes(Colunas,
        {{"data", type date}, {"aplicativo", type text}, {"turno", type text},
         {"horas_online", type number}, {"km_total", type number}, {"receita", Currency.Type},
         {"combustivel", Currency.Type}, {"outros_custos", Currency.Type}}, "en-US"),
    Textos = Table.TransformColumns(Tipos, {{"aplicativo", Text.Trim, type text}, {"turno", Text.Trim, type text}}),
    Invalidos = Table.SelectRows(Textos, each [data] = null or [horas_online] = null or [horas_online] <= 0
        or [km_total] = null or [km_total] < 0 or [receita] = null or [combustivel] = null or [outros_custos] = null
        or not List.Contains({"Uber", "99"}, [aplicativo])
        or not List.Contains({"Tarde", "Noite", "Madrugada"}, [turno])),
    Validados = if Table.IsEmpty(Textos) then error "O CSV precisa de pelo menos um turno."
        else if Table.IsEmpty(Invalidos) then Textos else error "O CSV contém turnos inválidos."
in
    Validados
