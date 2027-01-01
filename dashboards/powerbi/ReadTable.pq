(folder as text, name as text) as table =>
let
    Raw = Csv.Document(File.Contents(Root & "\data\" & folder & "\" & name & ".csv"),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Raw,[PromoteAllScalars=true]),
    Blank = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
    Types = List.Transform(Table.ColumnNames(Blank), each {_, 
        if List.Contains({"campaign","month","channel","status","zone","segment","stage"},_) then type text
        else if List.Contains({"stamp","placed","delivered","started"},_) then type datetime
        else if _="day" then type date
        else if _="minutes" then type number else Int64.Type}),
    Result = Table.TransformColumnTypes(Blank,Types,"en-US")
in Result
