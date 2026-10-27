# Planches de preuve JPEG (fiche #16) : assemble des captures moteur recadrées (gary-check) en grilles légendées.
# Usage : powershell -File tools/bosses/gary-planches-jpg.ps1 <dossier phase 1> <dossier phase 2> <dossier de sortie>
param([string]$p1, [string]$p2, [string]$out)
Add-Type -AssemblyName System.Drawing
New-Item -ItemType Directory -Force $out | Out-Null
$jpg = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
$ep = New-Object System.Drawing.Imaging.EncoderParameters 1
$ep.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), 84L
function Planche($name, $title, $items, $cols = 4) {
  $W = 560; $H = 392; $T = 44
  $rows = [Math]::Ceiling($items.Count / $cols)
  $bmp = New-Object System.Drawing.Bitmap ($W * $cols), ($H * $rows + $T)
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.Clear([System.Drawing.Color]::FromArgb(31, 25, 21))
  $g.DrawString($title, (New-Object System.Drawing.Font 'Segoe UI', 17, ([System.Drawing.FontStyle]::Bold)), [System.Drawing.Brushes]::Gold, 10, 8)
  $i = 0
  foreach ($it in $items) {
    $path, $label = $it
    if (Test-Path $path) {
      $img = [System.Drawing.Image]::FromFile((Resolve-Path $path))
      $x = ($i % $cols) * $W; $y = [Math]::Floor($i / $cols) * $H + $T
      $g.DrawImage($img, (New-Object System.Drawing.Rectangle $x, $y, ($W - 4), ($H - 4)), (New-Object System.Drawing.Rectangle 430, 0, 1060, 742), [System.Drawing.GraphicsUnit]::Pixel)
      $g.FillRectangle((New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(170, 0, 0, 0))), $x, $y, $W - 4, 26)
      $g.DrawString($label, (New-Object System.Drawing.Font 'Segoe UI', 11), [System.Drawing.Brushes]::White, $x + 6, $y + 3)
      $img.Dispose()
    }
    $i++
  }
  $bmp.Save((Join-Path $out "$name.jpg"), $jpg, $ep)
  $g.Dispose(); $bmp.Dispose()
}
Planche 'p1-spotlight-drop' 'Phase 1 · SPOTLIGHT DROP : viser, alerte (dressé, bras au ciel), bond, plat ventre, étourdi, relevé' @(
  @("$p1/spot_track-03.png", 'spot_track : il vise'), @("$p1/spot_lock-01.png", 'spot_lock : alerte, dressé'), @("$p1/spot_lock-04.png", 'spot_lock : tient'),
  @("$p1/spot_leap-01.png", 'spot_leap : appel'), @("$p1/spot_leap-02.png", 'spot_leap : en l''air'), @("$p1/spot_flop-02.png", 'spot_flop : impact'),
  @("$p1/spot_stunned-02.png", 'spot_stunned : face au sol, queue'), @("$p1/spot_getup-03.png", 'spot_getup : il se relève'))
Planche 'p1-attaques' 'Phase 1 · T-SHIRT VOLLEY et CORD SWEEP' @(
  @("$p1/volley_antic-01.png", 'volley_antic : vise, pompe'), @("$p1/volley_antic-04.png", 'volley_antic : pompe'), @("$p1/volley_fire-01.png", 'volley_fire : recul'),
  @("$p1/volley_fire-04.png", 'volley_fire : retour'), @("$p1/cord_sweep-01.png", 'cord_sweep : départ'), @("$p1/cord_sweep-03.png", 'cord_sweep : balayage'),
  @("$p1/cord_trip-02.png", 'cord_trip : trébuche'), @("$p1/cord_trip-03.png", 'cord_trip : assis'))
Planche 'p1-reactions-transition' 'Phase 1 · coup lourd, tee-shirt renvoyé, la tête saute (phase_pop), provocation, K.O., entrée' @(
  @("$p1/hit_heavy-01.png", 'hit_heavy'), @("$p1/parried-02.png", 'parried : aveuglé'), @("$p1/phase_pop-01.png", 'phase_pop : coup'),
  @("$p1/phase_pop-02.png", 'phase_pop : la tête est partie'), @("$p1/p1_taunt-02.png", 'p1_taunt : tape la pancarte'), @("$p1/ko-04.png", 'ko : assis, PAY ME NIGEL'),
  @("$p1/entrance-03.png", 'entrance : lumières'), @("$p1/entrance-04.png", 'entrance : tadam'))
Planche 'p2-gary-flail' 'Phase 2 · Gary sans tête de mousse : garde, fléau (projecteur au bout de la rallonge), K.O.' @(
  @("$p2/p2_idle-01.png", 'p2_idle'), @("$p2/p2_idle-04.png", 'p2_idle'), @("$p2/flail_antic-02.png", 'flail_antic : alerte'),
  @("$p2/flail_antic-04.png", 'flail_antic'), @("$p2/flail_spin-01.png", 'flail_spin'), @("$p2/flail_spin-03.png", 'flail_spin'),
  @("$p2/flail_spin-05.png", 'flail_spin : fin'), @("$p2/ko-04.png", 'ko'))
Planche 'visages' 'Visages en gros plan : mascotte (os : mâchoire, paupières, scotch, pupilles) et Gary (9 formes)' @(
  @("$p1/hit_heavy-face-00.png", 'mascotte : repos'), @("$p1/spot_lock-face-02.png", 'mascotte : spot_lock'), @("$p1/p1_taunt-face-02.png", 'mascotte : provocation'),
  @("$p1/morph-squash.png", 'mascotte : forme squash'), @("$p2/p2_idle-face-01.png", 'Gary : p2_idle'), @("$p2/morph-mouthOpen.png", 'Gary : mouthOpen'),
  @("$p2/morph-angry.png", 'Gary : angry'), @("$p2/morph-blink.png", 'Gary : blink'))
Write-Output "planches -> $out"

# 6e planche : concept / moteur (PNG -> JPEG)
$img = [System.Drawing.Image]::FromFile((Resolve-Path (Join-Path $out '..\planche-concept-moteur.png')))
$img.Save((Join-Path $out 'concept-moteur.jpg'), $jpg, $ep); $img.Dispose()
