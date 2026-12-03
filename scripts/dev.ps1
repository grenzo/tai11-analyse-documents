<#
.SYNOPSIS
  Lance une cible du Makefile dans le conteneur de developpement.

.DESCRIPTION
  Sur les postes Windows de l'equipe, ni make ni Node ne sont installes :
  ce script execute "make <cible>" dans le conteneur "dev" (compose.dev.yaml).
  Les cibles up, down et shell pilotent Docker directement depuis l'hote.

.EXAMPLE
  .\scripts\dev.ps1 check      # verification complete (lint, typage, tests, frontend)
  .\scripts\dev.ps1 up         # demarre PostgreSQL
  .\scripts\dev.ps1 shell      # ouvre un terminal dans le conteneur
  .\scripts\dev.ps1 dev        # API + interface : http://localhost:5173
#>
param(
    [Parameter(Position = 0)][string]$Target = "help",
    [Parameter(ValueFromRemainingArguments = $true)][string[]]$Rest
)
# Pas de $ErrorActionPreference = "Stop" : Docker ecrit sa progression sur stderr,
# ce que PowerShell 5.1 prendrait pour une erreur fatale. Le code de sortie fait foi.
$root = Split-Path -Parent $PSScriptRoot
$compose = @("compose", "-f", (Join-Path $root "compose.dev.yaml"))

switch ($Target) {
    "up"    { docker @compose up -d --wait db }
    "down"  { docker @compose down }
    "shell" { docker @compose run --rm dev bash }
    "dev"   { docker @compose run --rm --service-ports dev make dev }
    default { docker @compose run --rm dev make $Target @Rest }
}
exit $LASTEXITCODE
