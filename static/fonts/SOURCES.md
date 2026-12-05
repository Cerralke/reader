# Bundled reader fonts

Unmodified WOFF2 files from Adobe Source Serif and Fontsource npm packages (upstream Google Fonts). Source Serif 4 uses full variable fonts; other families use Latin and Latin Extended subsets. Both include Polish glyphs. Files are served locally; no runtime CDN requests.

- [Adobe Source Serif 4](https://github.com/adobe-fonts/source-serif/tree/release/WOFF2/VAR), official variable TTF WOFF2 files (roman and italic).
  Upstream Git blob SHAs: `cca344bfa7707992bf39271ee999e385c3727de2` (roman), `9fcf4743dfa259398b94c430ca009ef9a98048dd` (italic).
  License: OFL-1.1; see `source-serif-4-LICENSE.txt`.

- @fontsource-variable/inter 5.3.0 (Inter)
  npm integrity: `sha512-OupL48va4JNofb97w6NYeF9S7W/kHNKM0Er8Dem5nqi4jeOLrVJDoE8tZEpnMJmtkvNbB1EIPPwHcdkF6b1oUA==`
  License: OFL-1.1; see `inter-LICENSE.txt`.

- @fontsource-variable/atkinson-hyperlegible-next 5.3.0 (Atkinson Hyperlegible Next)
  npm integrity: `sha512-UnLzNUy1RWoLDfydAatP4NaRm99X/WbQEph7q/PymJnCFIOOwKOx3pBmp5ys8trO0dM+CKGuJgeZP9fAR4mQpA==`
  License: OFL-1.1; see `atkinson-hyperlegible-next-LICENSE.txt`.

- @fontsource/pt-mono 5.3.0 (PT Mono)
  npm integrity: `sha512-AKXUTYCdv53jAJyzk3AEns6PdOvL3u+AD9Y4Ms6BFFRC7WCqYOvywujYT3gs00sMBIPs/J8iY7SQljk3wRfovw==`
  License: OFL-1.1; see `pt-mono-LICENSE.txt`.

PT Mono supplies regular weight only; browsers synthesize bold and italic. Other families include variable weights and native italics. Font licenses apply independently from the engine MIT license.
