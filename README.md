# Cinetic-Ai

## BTC-update met fotorealistische AI-presentatrice

Stand van de cijfers: 25 december 2026, 20:24 (NL). Informatie, geen financieel advies.
De presentatrice bestaat niet: het gezicht is door een model gegenereerd. Vermeld bij publicatie dat het AI is.

Opnieuw maken: `voice.py` (tekst + stem) -> `market.py` (cijfers) -> `mix.py` + loudnorm (geluid) ->
`real/mixf.py`, `eyes.py`, `matte.py`, `coeffs.py`, `talk.py` (presentatrice) -> esbuild `scene_human.js` -> `finish.sh`.

### Bronnen
- Gezicht: StyleGAN2 FFHQ-gewichten uit TencentARC/GFPGAN v0.1.0 (mix van gegenereerde gezichten; ogen blauw gekleurd).
  Trainingsdata FFHQ is CC BY-NC-SA; controleer dit voor commercieel gebruik.
- Lipsync en beweging: OpenTalker/SadTalker (Apache 2.0). Verscherping: GFPGAN 1.4 (Apache 2.0).
- Uitsnede: BiRefNet-portrait via danielgatis/rembg.
- Stem: Piper nl_BE "nathalie" (dataset CC0). Synthetisch.
- Muziek en effecten: gegenereerd in mix.py. Studio: eigen three.js-scene.
- Cijfers: CoinMarketCap (prijs, 24u/7d/30d, angst-index), Crypto.com (uurkoersen, dagpiek).

### Twee versies
- Eerste presentatrice: `scene_human.js`, `render_human.cjs`, `finish.sh`, beeldjes in `real/host/`.
- Glamourversie (huidige): `./finish_glam.sh` doet alles achter elkaar: `narrate.py` (stem) -> `mix.py` -> `real/coeffs_glam.py`
  en `real/base.py` (hoofdbeweging) -> `real/lips.py` (lippen rechtstreeks uit het geluid) -> `scene_glam.js` -> mp4.
  `real/sync.py` meet hoe goed mond en stem gelijk lopen. Het portret komt uit `real/glamix.py` -> `style.py` -> `glam/matte.py`.
- `scene.js` + `render.cjs`: eerdere, geanimeerde 3D-versie. Gebruikt "brunette.glb" uit met4citizen/TalkingHead
  (Ready Player Me, CC BY-NC 4.0), die niet in deze repository zit.

### Niet in deze repository
Video's, geluid, modellen en pakketten staan er bewust niet in (zie `.gitignore`). Zelf ophalen:
- `npm install`; Python 3.11-omgeving in `real/v` met torch, torchvision, `numpy<2`, scipy, opencv-python-headless,
  librosa, safetensors, kornia, yacs, scikit-image, imageio, onnxruntime, pydub, av, facexlib; voor de stem `piper-tts` en `onnx`.
- Stem in `voice/`: `vits-piper-nl_BE-nathalie-medium` uit de k2-fsa/sherpa-onnx-release `tts-models`,
  daarna `python -m piper_tts.patch_voice_with_alignment <model.onnx>`.
- Broncode in `real/`: OpenTalker/SadTalker, TencentARC/GFPGAN, XPixelGroup/BasicSR.
- Gewichten in `real/w/`, met links vanuit `SadTalker/checkpoints` en `SadTalker/gfpgan/weights`:
  StyleGAN2-FFHQ en GFPGANv1.4 (GFPGAN-releases), SadTalker 256 en mappings (SadTalker v0.0.2-rc),
  detectie, landmarks en parsing (xinntao/facexlib), BiRefNet-portrait en u2net_human_seg (danielgatis/rembg).
- Stem 4 van de glamourversie: `sherpa-onnx-supertonic-3-tts-int8-2026-05-11` (release `tts-models`) en `sherpa-onnx-whisper-small`
  (release `asr-models`) van k2-fsa/sherpa-onnx, uitgepakt in `voice/new/`. Pakketten: `sherpa-onnx`, `librosa`, `soundfile`.
- Lipsync: justinjohn0306/Wav2Lip in `real/Wav2Lip`, `wav2lip_gan.pth` uit de release `models` in `real/w/`.

### Let op bij commercieel gebruik
- Wav2Lip staat alleen persoonlijk en niet-commercieel gebruik toe.
- Het gezicht komt uit een model dat is getraind op FFHQ (CC BY-NC-SA).
- Het Supertonic-model valt onder OpenRAIL-M.
