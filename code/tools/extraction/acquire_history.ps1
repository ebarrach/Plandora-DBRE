param(
    [Parameter(Mandatory)] [string] $Destination,
    [int[]] $Revisions = @(120,250,350)
)

$ErrorActionPreference = 'Stop'
$repository = 'https://svn.code.sf.net/p/plandora/code'
$sourcePaths = @(
    'mysql.sql'
    'release.txt'
    'java/com/pandora/dao/TaskDAO.java'
    'java/com/pandora/dao/PlanningRelationDAO.java'
    'java/com/pandora/dao/ProjectDAO.java'
    'java/com/pandora/dao/DataAccess.java'
    'java/com/pandora/dao/CostDAO.java'
    'java/com/pandora/dao/InvoiceDAO.java'
)
$root = [System.IO.Path]::GetFullPath($Destination)
$workspace = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$experiment = Join-Path $workspace 'code/experiments'
if (-not $root.StartsWith(($experiment + [System.IO.Path]::DirectorySeparatorChar), [System.StringComparison]::OrdinalIgnoreCase)) {
    throw 'Select a destination below code/experiments.'
}
foreach ($revision in $Revisions) {
    $snapshot = Join-Path $root "r$revision"
    foreach ($path in $sourcePaths) {
        $target = Join-Path $snapshot $path
        if (Test-Path -LiteralPath $target) {
            Write-Output "r$revision $path already present"
            continue
        }
        New-Item -ItemType Directory -Force (Split-Path $target) | Out-Null
        svn export --quiet -r $revision "$repository/$path@$revision" $target
        if ($LASTEXITCODE -ne 0) { throw "SVN export failed: r$revision $path" }
        Write-Output "r$revision $path exported"
    }
    svn log --xml -r $revision "$repository/"
    if ($LASTEXITCODE -ne 0) { throw "SVN log failed: r$revision" }
}
