#requires -Version 7.0
param([ValidateSet('Synth','Effects','Local','V41')][string]$Music='Synth')
$ErrorActionPreference='Stop'
Push-Location -LiteralPath (Join-Path $PSScriptRoot '..')
try {
    New-Item -ItemType Directory -Path work,output -Force | Out-Null
    $track='assets/local/bgm.flac'
    if($Music -in @('Local','V41') -and !(Test-Path -LiteralPath $track)){
        throw "Supply $track or use -Music Synth or Effects"
    }
    if($Music -eq 'Synth'){
        node audio/score.cjs
    }else{
        node audio/score.cjs --effects
    }
    if($LASTEXITCODE){throw 'Synthesis failed'}
    ffmpeg -v error -y -f s16le -ar 48000 -ac 2 -i work/sound.pcm -af 'highpass=f=36,lowpass=f=12500' work/sound.wav
    if($LASTEXITCODE){throw 'Filter failed'}
    if($Music -in @('Synth','Effects')){
        ffmpeg -v error -y -i work/sound.wav -af 'volume=-0.45dB' -c:a pcm_s24le work/mix.wav
    }else{
        # V41 preserves the original 105 bpm edit. Local uses a generic linear excerpt.
        if($Music -eq 'V41'){
            $duration=ffprobe -v error -show_entries format=duration -of csv=p=0 $track
            if($LASTEXITCODE -or [Math]::Abs([double]$duration-122.645) -gt 0.05){
                throw 'V41 requires the 122.645s master. For other tracks use -Music Local.'
            }
            $bed=@"
[0:a:0]aresample=48000,asplit=2[first][last];
[first]atrim=end_sample=3614674,asetpts=PTS-STARTPTS[lead];
[last]atrim=start_sample=5260389,asetpts=PTS-STARTPTS[tail];
[lead][tail]acrossfade=ns=109714:c1=qsin:c2=qsin,adelay=111840S:all=1,apad=whole_len=4224000,atrim=end_sample=4224000,afade=t=out:st=87.45:d=0.55,volume=-0.5dB[music];
"@
        }else{
            $bed='[0:a:0]aresample=48000,apad=whole_len=4224000,atrim=end_sample=4224000,afade=t=in:d=0.4,afade=t=out:st=85:d=3,volume=-3dB[music];'
        }
        $filter=$bed+'[1:a:0]volume=-0.45dB[fx];[fx][music]amix=inputs=2:duration=first:normalize=0,aresample=192000,alimiter=limit=0.84:attack=5:release=100:level=0:latency=1,aresample=48000,atrim=end_sample=4224000[mix]'
        ffmpeg -v error -y -i $track -i work/sound.wav -filter_complex $filter -map '[mix]' -map_metadata -1 -c:a pcm_s24le work/mix.wav
    }
    if($LASTEXITCODE){throw 'Audio mix failed'}
    ffmpeg -v error -y -i work/mix.wav -c:a flac -compression_level 6 output/HDU_Mix.flac
    if($LASTEXITCODE){throw 'FLAC export failed'}
} finally {Pop-Location}
