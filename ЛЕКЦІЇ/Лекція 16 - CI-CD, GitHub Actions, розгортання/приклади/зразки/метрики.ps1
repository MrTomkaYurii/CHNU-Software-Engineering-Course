# Метрики доставки з таблиці: час коміту, час розгортання, стан (ok, fail, fix).
param([string]$File = "$PSScriptRoot/розгортання.csv")
$rows = Import-Csv $File
$hours = @($rows | ForEach-Object { ([datetime]$_.deployed - [datetime]$_.commit).TotalHours } | Sort-Object)
function At([double]$share) { $hours[[math]::Ceiling($share * $hours.Count) - 1] }
$days = @($rows | ForEach-Object { ([datetime]$_.deployed).Date } | Sort-Object -Unique).Count
"Розгортань на день: $($rows.Count / $days)"
"Час до змін, медіана: $(At 0.5) год, 95-й процентиль: $(At 0.95) год"
"Середнє: $([math]::Round(($hours | Measure-Object -Average).Average, 1)) год"
"Невдалих змін: $(100 * @($rows | Where-Object state -eq fail).Count / $rows.Count) %"
"Переробок: $(100 * @($rows | Where-Object state -eq fix).Count / $rows.Count) %"
