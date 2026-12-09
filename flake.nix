{
  description = "articulate: metaphor explainer videos and decks";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin" ];
      forAll = f: nixpkgs.lib.genAttrs systems (s: f nixpkgs.legacyPackages.${s});
    in {
      devShells = forAll (pkgs: {
        default = pkgs.mkShell {
          packages = [
            (pkgs.python3.withPackages (p: [ p.pillow p.pyyaml p.python-pptx ]))
            pkgs.pandoc            # .docx / .html / .odt briefs -> markdown
            pkgs.poppler-utils     # .pdf briefs -> text (pdftotext)
            pkgs.ffmpeg-headless   # video + audio
            pkgs.librsvg           # rsvg-convert: SVG -> PNG
            pkgs.marp-cli          # Markdown -> slides (HTML / PDF / PPTX)
            pkgs.piper-tts         # neural text-to-speech (needs a voice: ./art voices)
            pkgs.espeak-ng         # robotic fallback voice, works offline
          ] ++ pkgs.lib.optional pkgs.stdenv.hostPlatform.isLinux pkgs.chromium;   # marp: PDF / PPTX export
          # macOS has no Nix chromium: marp uses the installed Google Chrome instead
          shellHook = if pkgs.stdenv.hostPlatform.isLinux then ''
            export CHROME_PATH=${pkgs.chromium}/bin/chromium
          '' else ''
            [ -x "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" ] && \
              export CHROME_PATH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
          '';
        };
      });
    };
}
