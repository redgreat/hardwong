$sc='D:/Program Files/OpenSCAD/openscad.com'
Set-Location $PSScriptRoot
foreach($n in 'base','lid','deck','boot','stopper','lens','seal','stem'){
 & $sc -D ('part="'+$n+'"') --export-format binstl -o "stl/$n.stl" GNSSWong.scad 2> "stl/$n.log"
 if($LASTEXITCODE -ne 0){throw $n}
}

