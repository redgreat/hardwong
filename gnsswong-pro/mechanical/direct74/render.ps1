param([string]$view)
$path=$pwd.Path
$browser="C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
$url=([uri]"$path/GNSSWong74.html").AbsoluteUri+"#$view"
$argsEdge=@('--headless=new','--disable-extensions','--no-first-run','--disable-background-networking','--enable-unsafe-swiftshader','--use-angle=swiftshader','--window-size=1040,1120',"--user-data-dir=$env:TEMP/gw74view$view","--screenshot=$path/$view.png",$url)
Start-Process -FilePath $browser -WindowStyle Hidden -ArgumentList $argsEdge -Wait

