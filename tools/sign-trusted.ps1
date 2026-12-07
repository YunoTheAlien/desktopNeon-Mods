# Signs mods-trusted.txt (rows joined by LF, then "# signed <base64>", RSA SHA-256) with a key kept off this repo.
# powershell -File tools/sign-trusted.ps1 -List release/mods-trusted.txt -Key <path to the key>
param([Parameter(Mandatory = $true)][string]$List, [Parameter(Mandatory = $true)][string]$Key)
$rows = ([IO.File]::ReadAllText($List) -replace "`r`n", "`n").TrimEnd("`n")
$rsa = New-Object System.Security.Cryptography.RSACryptoServiceProvider
$rsa.PersistKeyInCsp = $false
$rsa.FromXmlString([IO.File]::ReadAllText($Key))
$signature = [Convert]::ToBase64String($rsa.SignData([Text.Encoding]::UTF8.GetBytes($rows), 'SHA256'))
[IO.File]::WriteAllText($List, $rows + "`n# signed " + $signature + "`n", (New-Object Text.UTF8Encoding $false))
Write-Output ("signed " + $List)
