$ErrorActionPreference = "Stop"

$apiKey = $env:ELEVENLABS_API_KEY
if (-not $apiKey) {
    throw "ELEVENLABS_API_KEY is not set."
}

$outFile = Join-Path $PSScriptRoot "across-the-same-sky-duet.mp3"

$lyrics = @'
[Verse 1 - Voice A]
I wake where the sunrise touches my window
You sleep where the moon lays silver on stone
Different skies, but I still feel your echo
Turning this quiet into something like home

[Verse 2 - Voice B]
I count the headlights crossing through the rain
Like little stars that learned to move
Your city sleeps beyond another train
But I still wake and reach for you

[Pre-Chorus - Voice A]
Every mile says let go, but I don't listen
I keep your name like a light in my hands

[Pre-Chorus - Voice B]
If morning finds me miles away
I'll send my heart ahead of me

[Chorus - Both]
Hold on, love, we're not too late
We're only bending with the road
Two hearts learning how to wait
Still beating closer than we know
Across the dark, across the blue
I choose the way that leads to you
Hold on, love, through every goodbye
We're still under the same sky

[Bridge - Call and Response]
Voice A: I'll cross the distance
Voice B: I'll leave a light on
Voice A: I'll keep believing
Voice B: Till the night is gone

[Both]
And when the morning breaks in two
I'll find my way back home to you

[Final Chorus - Both]
Hold on, love, we're not too late
We're only bending with the road
Two hearts learning how to wait
Still beating closer than we know
Across the dark, across the blue
I choose the way that leads to you
Hold on, love, through every goodbye
We're still under the same sky
'@

$prompt = @"
Create a studio-quality cinematic pop ballad duet titled "Across The Same Sky".
Use two distinct vocalists, Voice A and Voice B, with gentle emotional delivery and clear duet separation.
Mood: hopeful, romantic, intimate, expansive.
Instrumentation: soft piano intro, warm strings, subtle ambient pads, restrained cinematic drums, swelling final chorus.
Tempo: 72 BPM, 4/4.
Structure: Verse 1, Verse 2, Pre-Chorus, Chorus, Bridge with call-and-response, Final Chorus.
Use the following original lyrics. Keep the words intelligible and preserve the duet labels as performance guidance, not spoken narration:

$lyrics
"@

$body = @{
    prompt = $prompt
    music_length_ms = 90000
    model_id = "music_v1"
    force_instrumental = $false
} | ConvertTo-Json -Depth 8

$headers = @{
    "xi-api-key" = $apiKey
    "Content-Type" = "application/json"
}

Invoke-WebRequest `
    -Uri "https://api.elevenlabs.io/v1/music?output_format=mp3_44100_128" `
    -Method Post `
    -Headers $headers `
    -Body $body `
    -OutFile $outFile

Write-Output $outFile
