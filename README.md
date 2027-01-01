# 7,000 Ways to Say I'm Sorry

An interactive apology film: seven scenes, 7,021 living languages, one letter.

## Run it
1. Copy `.env.example` to `.env` and set `DATABASE_URL`.
2. `npm install`, then `npm run dev`.

## Deploy to Vercel
1. Import the repository. The Next.js defaults are correct.
2. Add a PostgreSQL database (Neon, Supabase or similar) and set `DATABASE_URL`.
3. Deploy. The `letters` table is created the first time a letter is saved or opened.

The database stores saved letters only. Languages are served as static JSON.

## Language data
`public/data/languages.json` holds every entry. Status values: `2` two or more sources agree, `1` one source, `0.5` related word only, `0` nothing found.

To rebuild it, place the source files in one folder and run the scripts in `scripts/dataset`:
- `filter_wiktionary.py` and `filter_wiktionary_forgive.py`: pipe in the Kaikki raw export.
- `extract_tatoeba.py`: Tatoeba `sentences`, `links` and `transcriptions` exports.
- `extract_wikivoyage.py`: the Wikivoyage articles dump (`voy.bz2`).
- `build.py <folder>`, then `node scripts/dataset/finalize.mjs <folder>`.

`build.py` also reads ISO 639-3 (`iso.tab`), Glottolog (`glottolog.csv`), IDS (`ids_*.csv`) and GATITOS (`gat/`). Known source errors are listed in `DENY`.

The combined dataset is CC BY-SA 4.0. Credits are on `/sources`.
