import type { Metadata } from "next";
import Link from "next/link";
import stats from "@/data/stats.json";

export const metadata: Metadata = {
  title: "Where the words come from | 7,000 Ways to Say I'm Sorry",
  description: "Sources, licences and verification for every translation.",
};

const n = (v: number) => v.toLocaleString("en-US");

const SOURCES = [
  { name: "ISO 639-3, SIL International", url: "https://iso639-3.sil.org/", licence: "Code tables, used under SIL's terms", use: "The list of living individual languages." },
  { name: "Glottolog", url: "https://glottolog.org/", licence: "CC BY 4.0", use: "Coordinates, families, countries and alternative names." },
  { name: "Wiktionary, via Kaikki", url: "https://kaikki.org/", licence: "CC BY-SA 4.0", use: "Translations of \"I'm sorry\" and \"sorry\", and words for \"forgive\"." },
  { name: "Tatoeba", url: "https://tatoeba.org/", licence: "CC BY 2.0 FR", use: "Sentences linked directly to \"I'm sorry\" and \"Sorry\"." },
  { name: "GATITOS, Google Research", url: "https://huggingface.co/datasets/google/smol", licence: "CC BY 4.0", use: "Professional translations for under-resourced languages." },
  { name: "Wikivoyage phrasebooks", url: "https://en.wikivoyage.org/wiki/List_of_phrasebooks", licence: "CC BY-SA 4.0", use: "Phrases and pronunciation respellings." },
  { name: "Intercontinental Dictionary Series", url: "https://ids.clld.org/", licence: "CC BY 4.0", use: "Words for \"to forgive\" and \"to regret\" in smaller languages." },
  { name: "Published phrase guides", url: "https://lingonets.com/how-to-say-sorry-in-different-languages/", licence: "Cited for single phrases", use: "Six languages of India where at least three guides give the same phrase." },
  { name: "Natural Earth, via world-atlas", url: "https://github.com/topojson/world-atlas", licence: "Public domain", use: "Country outlines on the map." },
];

const LEVELS = [
  { label: "Cross-checked", count: stats.verified, text: "The same phrase appears in at least two independent sources." },
  { label: "One source", count: stats.sourced, text: "One source records the phrase. A fluent speaker has not confirmed it for this site." },
  { label: "Related word only", count: stats.related, text: "No apology was found, so the entry shows a word such as \"to forgive\" and says so." },
  { label: "Not found yet", count: stats.missing, text: "No reliable written translation was found. The entry stays empty." },
];

export default function SourcesPage() {
  return (
    <main className="stage min-h-dvh px-5 py-12 sm:py-20">
      <div className="mx-auto max-w-3xl">
        <Link href="/" className="inline-flex min-h-11 items-center text-ash hover:text-ivory">
          Back to the film
        </Link>
        <h1 className="mt-4 font-title text-5xl leading-[1.08] text-balance sm:text-6xl">Where the words come from</h1>
        <p className="mt-5 text-lg text-pretty text-sand">
          There are {n(stats.total)} living languages in the ISO 639-3 standard. Most of them have no published translation of &ldquo;I&rsquo;m sorry&rdquo;. Nothing here was machine translated or guessed to fill a gap.
        </p>
        <h2 className="mt-14 font-title text-3xl">How sure each entry is</h2>
        <dl className="mt-4 border-t border-line">
          {LEVELS.map((l) => (
            <div key={l.label} className="grid grid-cols-[6rem_1fr] gap-4 border-b border-line py-4 sm:grid-cols-[8rem_1fr]">
              <dd className="font-title text-3xl text-candle tabular-nums">{n(l.count)}</dd>
              <div>
                <dt className="font-medium">{l.label}</dt>
                <dd className="mt-0.5 text-sand">{l.text}</dd>
              </div>
            </div>
          ))}
        </dl>
        <h2 className="mt-14 font-title text-3xl">Sources and licences</h2>
        <ul className="mt-4 border-t border-line">
          {SOURCES.map((s) => (
            <li key={s.name} className="border-b border-line py-4">
              <a href={s.url} target="_blank" rel="noreferrer" className="font-medium underline decoration-ember underline-offset-4 hover:text-candle">
                {s.name}
              </a>
              <p className="mt-1 text-sand">{s.use}</p>
              <p className="text-sm text-ash">{s.licence}</p>
            </li>
          ))}
        </ul>
        <p className="mt-8 text-sand">
          The combined dataset is available as{" "}
          <a href="/data/languages.json" className="underline decoration-ember underline-offset-4 hover:text-candle">
            structured JSON
          </a>{" "}
          under CC BY-SA 4.0, the licence its share-alike sources require.
        </p>
        <h2 className="mt-14 font-title text-3xl">Music and sound</h2>
        <p className="mt-3 text-sand">The score, the heartbeat and every effect are original. Your browser plays them live, and no recordings are used.</p>
      </div>
    </main>
  );
}
