param(
    [string]$Dir = "",
    [string]$Voice = "Microsoft Huihui Desktop"
)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Speech

$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
try { $synth.SelectVoice($Voice) } catch { Write-Output "voice fallback: $($_.Exception.Message)" }
$synth.Rate = 0
$synth.Volume = 100

$fmt = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(
    44100,
    [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen,
    [System.Speech.AudioFormat.AudioChannel]::Mono
)

Get-ChildItem (Join-Path $Dir "*.txt") | Sort-Object Name | ForEach-Object {
    $out = [System.IO.Path]::ChangeExtension($_.FullName, ".wav")
    $text = (Get-Content $_.FullName -Raw -Encoding UTF8).Trim()
    if ([string]::IsNullOrWhiteSpace($text)) { return }
    $synth.SetOutputToWaveFile($out, $fmt)
    $synth.Speak($text)
    $synth.SetOutputToNull()
    Write-Output ("{0}  {1:N1} s" -f $_.BaseName, ((Get-Item $out).Length / 88200))
}
$synth.Dispose()

