// Power Query (M) connection for Balanço Anual de Vendas.
// The semantic model already contains these three queries; this file is the reference copy.
// Requirement: the free SQLite ODBC driver ("SQLite3 ODBC Driver").

// 1. ProjectFolder (parameter) - the project folder on your machine (the one that holds data\balanco_anual.sqlite).
//    Run set-path.ps1 (next to the .pbip) once, or change it in Power BI: Transform data > Edit parameters.
ProjectFolder = "C:\pbi-templates\models\vendas\balanco_anual" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true];

// 2. SQLiteTable - loads one table of data\balanco_anual.sqlite. Every table of the model uses it:
//    Source = SQLiteTable("tb_produtos")
SQLiteTable = (tableName as text) as table =>
let
    // Every table of the project database, through the SQLite ODBC driver
    Source = Odbc.DataSource("Driver={SQLite3 ODBC Driver};Database=" & ProjectFolder & "\data\balanco_anual.sqlite;", [HierarchicalNavigation = false]),
    Data = Table.SelectRows(Source, each [Name] = tableName){0}[Data]
in
    Data;

// 3. SQLiteQuery - runs any SQL against the same database (Power BI asks once to approve native queries).
SQLiteQuery = (sql as text) as table =>
let
    // Any SQL against the project database, e.g. SQLiteQuery("SELECT * FROM tb_produtos LIMIT 10")
    Source = Odbc.Query("Driver={SQLite3 ODBC Driver};Database=" & ProjectFolder & "\data\balanco_anual.sqlite;", sql)
in
    Source;
