# Contributing

Bug reports, corrections to the documentation and fixes to the pipeline are welcome. The film itself (subjects, cut, tagline, score) is the author's work, so please open an issue before proposing a change to it. To make your own version, fork the repository.

## Before a pull request

1. Run the checks. They need Python 3.11 and nothing else, no keys and no paid calls:

   ```bash
   python3 .github/scripts/check_repo.py
   ```

2. If you change a script's command line, update `AGENTS.md` in the same commit.
3. If you change framing, retiming or the score, include the measurement from *Acceptance* in `AGENTS.md`.
4. Do not edit `cuts/cut.py`. It is the locked pilot; a new version is a new file beside it.

## Never commit

- API keys or `.env`
- Generated stills, clips, takes or renders (see `EXCLUDED.md`)
- Frames or sound from the reference films

## Licence

Contributions are accepted under the licence of the files they change: [MIT](LICENSE) for code, [CC BY 4.0](LICENSES/DOCS.md) for prompts and documentation.
