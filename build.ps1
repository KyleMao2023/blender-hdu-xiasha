#requires -Version 7.0
[CmdletBinding()]
param(
    [ValidateSet('Model','Preview','Film','Audio')][string]$Target='Model',
    [ValidateSet('Synth','Effects','Local','V41')][string]$Music='Synth',
    [string]$Blender,
    [ValidateRange(0,128)][int]$Threads=0
)
$ErrorActionPreference='Stop'
function Assert-CommandSucceeded([string]$Step){
    if($LASTEXITCODE -ne 0){throw "$Step failed (exit $LASTEXITCODE)"}
}
function Find-Blender {
    if($Blender){return (Get-Command $Blender -CommandType Application -ErrorAction Stop).Source}
    $onPath=Get-Command blender.exe -ErrorAction SilentlyContinue
    if($onPath){return $onPath.Source}
    $locations=@($env:ProgramFiles)
    $locations+=Get-PSDrive -PSProvider FileSystem | Where-Object {$_.Root -match '^[A-Za-z]:\\$'} |
        ForEach-Object {Join-Path $_.Root 'Program Files'}
    foreach($location in $locations){
        $candidate=Join-Path $location 'Blender Foundation/Blender 5.2/blender.exe'
        if(Test-Path -LiteralPath $candidate){return $candidate}
    }
    throw 'Blender 5.2 not found. Pass -Blender with the full path to blender.exe.'
}

function Export-Flight([bool]$Phone,[int]$Samples,[int]$Step){
    if($Phone){
        $env:PORTRAIT='1'
        $label='Phone'
        $width=if($Step -eq 1){1080}else{360}
        $destination='output/HDU_Vertical.mp4'
    }else{
        $env:PORTRAIT=$null
        $label='Wide'
        $width=if($Step -eq 1){1920}else{640}
        $destination='output/HDU_Flight.mp4'
    }
    Write-Host "Rendering $label"
    & ./work/render.exe $width $Samples 0 5280 $Step "work/$label.mp4" 2>"work/$label.log"
    Assert-CommandSucceeded "Rendering $label (see work/$label.log)"
    ffmpeg -v error -y -i "work/$label.mp4" -i work/mix.wav -f ffmetadata -i flight/flight.ffmeta `
        -map 0:v:0 -map 1:a:0 -map_metadata 2 -map_chapters 2 -c:v copy -c:a aac -b:a 256k -movflags +faststart $destination
    Assert-CommandSucceeded "Muxing $label"
    $info=ffprobe -v error -of json -show_streams -show_chapters $destination | ConvertFrom-Json
    Assert-CommandSucceeded "Probing $label"
    if($info.chapters.Count -ne 20 -or [int]$info.streams[0].nb_frames -ne (5280/$Step) -or
       $info.streams[0].width -ne $width -or [double]$info.streams[0].duration -ne 88 -or
       [double]$info.streams[1].duration -ne 88){throw "Unexpected $label video or audio metadata"}
    ffmpeg -v error -xerror -i $destination -map 0:v:0 -map 0:a:0 -f null -
    Assert-CommandSucceeded "Decoding $label"
}

function Export-Viewer([int]$Samples){
    $env:HDU_POSTER='1'
    $env:PORTRAIT=$null
    & ./work/render.exe 1600 $Samples 450 451 1
    Assert-CommandSucceeded 'Wide poster'
    $env:PORTRAIT='1'
    & ./work/render.exe 900 $Samples 451 452 1
    Assert-CommandSucceeded 'Phone poster'
    magick work/f0450.ppm -strip -quality 92 output/HDU_Cover_Wide.jpg
    Assert-CommandSucceeded 'Wide poster conversion'
    magick work/p0451.ppm -strip -quality 92 output/HDU_Cover_Phone.jpg
    Assert-CommandSucceeded 'Phone poster conversion'
    $env:PORTRAIT=$null
    $env:HDU_POSTER=$null
    $env:NO_HUD='1'
    $env:HDU_GUIDE='1'
    & ./work/render.exe 2304 $Samples 2400 2401 1
    Assert-CommandSucceeded 'Top-down guide'
    magick work/f2400.ppm -gravity center -crop 1296x1296+0+0 +repage -strip -quality 91 output/campus.jpg
    Assert-CommandSucceeded 'Guide conversion'
    node viewer/guide.cjs
    Assert-CommandSucceeded 'Chapter guide'
    Copy-Item -LiteralPath viewer/index.html -Destination output/index.html -Force
}

$previous=@{}
Push-Location -LiteralPath $PSScriptRoot
try {
    foreach($key in 'PORTRAIT','HDU_POSTER','NO_HUD','HDU_GUIDE','HDU_VERIFY_PUBLIC'){
        $previous[$key]=[Environment]::GetEnvironmentVariable($key)
        if(Test-Path -LiteralPath "Env:$key"){Remove-Item -LiteralPath "Env:$key"}
    }
    New-Item -ItemType Directory -Path work,output -Force | Out-Null
    if($Target -ne 'Model'){
        $tools=@('node','ffmpeg','ffprobe')
        if($Target -ne 'Audio'){$tools+='g++','magick'}
        foreach($tool in $tools){Get-Command $tool -CommandType Application -ErrorAction Stop | Out-Null}
        if($Music -in 'Local','V41' -and !(Test-Path -LiteralPath assets/local/bgm.flac)){
            throw 'Missing assets/local/bgm.flac. Use -Music Synth or Effects.'
        }
    }
    if($Target -eq 'Audio'){& ./audio/mix.ps1 -Music $Music;return}
    if(!$IsWindows){throw 'The current build script targets Windows.'}
    $exe=Find-Blender
    Write-Host "Building scene with $exe"
    $argsBlender=@('-b','--factory-startup','-noaudio','-t',$Threads,'--python-exit-code','1')
    & $exe @argsBlender -P blender/campus.py *> work/build.log
    Assert-CommandSucceeded 'Scene build (see work/build.log)'
    if(!(Test-Path -LiteralPath assets/local/sign.png)){$env:HDU_VERIFY_PUBLIC='1'}
    & $exe @argsBlender output/HDU_Xiasha.blend -P tests/verify_scene.py *> work/qa.log
    Assert-CommandSucceeded 'Scene verification (see work/qa.log)'
    if(Select-String -LiteralPath work/qa.log -SimpleMatch -Pattern 'OFFSCREEN'){throw 'Offscreen marker. See work/qa.log'}
    Write-Host 'Verified output/HDU_Xiasha.blend'
    if($Target -eq 'Model'){return}
    g++ -std=c++17 -O3 -ffast-math -finput-charset=UTF-8 -fexec-charset=UTF-8 renderer/render.cpp -o work/render.exe -lopengl32 -lgdi32
    Assert-CommandSucceeded 'Compiling renderer'
    & ./audio/mix.ps1 -Music $Music
    $step=if($Target -eq 'Preview'){4}else{1}
    $samples=if($Target -eq 'Preview'){1}else{3}
    Export-Flight $false $samples $step
    Export-Flight $true $samples $step
    Export-Viewer $samples
    Write-Host 'Ready. Open output/index.html'
} finally {
    foreach($key in $previous.Keys){
        if($null -eq $previous[$key]){
            if(Test-Path -LiteralPath "Env:$key"){Remove-Item -LiteralPath "Env:$key"}
        }else{
            Set-Item -LiteralPath "Env:$key" -Value $previous[$key]
        }
    }
    Pop-Location
}
